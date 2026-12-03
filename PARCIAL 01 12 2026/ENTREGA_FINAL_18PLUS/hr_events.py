from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.hr import HREventCreate, HREventResponse
from app.schemas.provisioning import WorkflowExecutionResponse
from app.models.hr import HREvent, Employee
from app.models.provisioning import WorkflowExecution
from app.api.deps import get_current_user
from app.services.jml_engine import JMLEngine
from app.services.audit_service import AuditService
from app.services.n8n_service import N8NService, N8NUnavailableException, N8NExecutionException
from app.config import settings
from app.utils.security import generate_idempotency_key, generate_correlation_id
from app.models.auth import User

router = APIRouter()

@router.get("/", response_model=List[HREventResponse])
def list_hr_events(
    skip: int = 0,
    limit: int = 50,
    event_type: Optional[str] = None,
    status_filter: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(HREvent)
    if event_type:
        query = query.filter(HREvent.event_type == event_type)
    if status_filter:
        query = query.filter(HREvent.status == status_filter)
    return query.order_by(HREvent.created_at.desc()).offset(skip).limit(limit).all()

@router.post("/", response_model=HREventResponse)
def create_hr_event(
    event_in: HREventCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    emp = db.query(Employee).filter(Employee.id == event_in.employee_id).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Empleado no encontrado")

    idempotency_key = generate_idempotency_key(
        event_in.event_type,
        f"{event_in.employee_id}:{event_in.effective_date}"
    )

    # Check for existing duplicate event
    existing = db.query(HREvent).filter(HREvent.idempotency_key == idempotency_key).first()
    if existing:
        return existing

    correlation_id = generate_correlation_id()
    event = HREvent(
        event_type=event_in.event_type,
        employee_id=event_in.employee_id,
        effective_date=event_in.effective_date,
        status="PENDING",
        idempotency_key=idempotency_key,
        correlation_id=correlation_id,
        source=event_in.source,
        payload=event_in.payload
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    AuditService.log_action(
        db=db,
        action="REGISTER_HR_EVENT",
        resource="HR_EVENTS",
        user=current_user,
        resource_id=event.id,
        correlation_id=correlation_id,
        details={"event_type": event.event_type, "employee": emp.email}
    )
    return event

@router.post("/{event_id}/execute", response_model=WorkflowExecutionResponse)
def execute_hr_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    exec_payload: Optional[Dict[str, Any]] = None,
    direct: bool = False,
    x_jml_api_key: Optional[str] = Header(None, alias="x-jml-api-key")
):
    event = db.query(HREvent).filter(HREvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evento de RRHH no encontrado")

    emp = db.query(Employee).filter(Employee.id == event.employee_id).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Colaborador asociado al evento no existe")

    # 1. Ejecución invocada por n8n (mediante webhook authenticated call)
    is_n8n_caller = bool(
        x_jml_api_key and (x_jml_api_key == settings.JML_WEBHOOK_SECRET or x_jml_api_key == settings.N8N_API_KEY)
    ) or bool(exec_payload and exec_payload.get("execution_engine") == "N8N_ENGINE")

    if is_n8n_caller or direct:
        engine_name = "N8N_ENGINE" if is_n8n_caller else "INTERNAL_DIRECT"
        n8n_exec_id = (exec_payload or {}).get("n8n_execution_id")
        try:
            execution = JMLEngine.process_event(
                db=db,
                event_id=event.id,
                operator_user=current_user,
                execution_engine=engine_name,
                n8n_execution_id=n8n_exec_id
            )
            if execution.status == "FAILED":
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail={
                        "status": "FAILED",
                        "correlation_id": event.correlation_id,
                        "execution_id": execution.id,
                        "message": execution.error_message or "Upstream IAM adapter failure; transaction rolled back and security incident logged."
                    }
                )
            return execution
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error en ejecución: {str(e)}")

    # 2. Ejecución iniciada desde el portal de usuario: activar n8n como motor principal
    n8n_payload = {
        "event_id": event.id,
        "employee_id": event.employee_id,
        "first_name": emp.first_name,
        "last_name": emp.last_name,
        "email": emp.email,
        "hire_date": str(event.effective_date),
        "correlation_id": event.correlation_id,
        "event_type": event.event_type,
        "department_id": emp.department_id,
        "position_id": emp.position_id
    }
    if event.payload:
        n8n_payload.update(event.payload)

    try:
        # Activar workflow en n8n
        n8n_res = N8NService.trigger_workflow(event.event_type, n8n_payload)
        
        # Recuperar la ejecución persistida por el motor
        execution = db.query(WorkflowExecution).filter(
            WorkflowExecution.hr_event_id == event.id
        ).order_by(WorkflowExecution.started_at.desc()).first()

        if execution:
            return execution
        
        # Si n8n respondió pero la ejecución aún no se reflejó
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Workflow de n8n ejecutado pero no se encontró registro de ejecución persistido"
        )

    except N8NUnavailableException as e:
        # Restricción 12: Si n8n no está disponible, mostrar el estado correspondiente sin ocultar el fallo
        db.rollback()
        event = db.query(HREvent).filter(HREvent.id == event_id).first()
        if event:
            event.status = "FAILED"
            event.result_summary = f"Fallo de motor n8n: {str(e)}"
            db.commit()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Motor de orquestación n8n no disponible: {str(e)}"
        )
    except N8NExecutionException as e:
        db.rollback()
        event = db.query(HREvent).filter(HREvent.id == event_id).first()
        if event:
            event.status = "FAILED"
            event.result_summary = f"Fallo en workflow de n8n: {str(e)}"
            db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error devuelto por n8n: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        event = db.query(HREvent).filter(HREvent.id == event_id).first()
        if event:
            event.status = "FAILED"
            event.result_summary = f"Error en ejecución: {str(e)}"
            db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error en ejecución: {str(e)}"
        )

