from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.provisioning import (
    ConnectedSystemResponse, ConnectedSystemCreate,
    AccountResponse, WorkflowExecutionResponse, EntitlementResponse
)
from app.models.provisioning import (
    ConnectedSystem, Account, WorkflowExecution, Entitlement
)
from app.api.deps import get_current_user
from app.services.reconciliation_service import ReconciliationService
from app.services.jml_engine import JMLEngine
from app.services.audit_service import AuditService
from app.models.auth import User

router = APIRouter()

@router.get("/connected-systems", response_model=List[ConnectedSystemResponse])
def list_connected_systems(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(ConnectedSystem).all()

@router.post("/connected-systems", response_model=ConnectedSystemResponse)
def create_connected_system(
    sys_in: ConnectedSystemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing = db.query(ConnectedSystem).filter(ConnectedSystem.name == sys_in.name).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Sistema ya registrado")
    system = ConnectedSystem(**sys_in.model_dump())
    db.add(system)
    db.commit()
    db.refresh(system)
    return system

@router.get("/accounts", response_model=List[AccountResponse])
def list_accounts(
    skip: int = 0,
    limit: int = 100,
    system_id: Optional[str] = None,
    status_filter: Optional[str] = None,
    is_orphan: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Account)
    if system_id:
        query = query.filter(Account.system_id == system_id)
    if status_filter:
        query = query.filter(Account.status == status_filter)
    if is_orphan is True:
        query = query.filter(Account.employee_id == None)
    return query.offset(skip).limit(limit).all()

@router.get("/entitlements", response_model=List[EntitlementResponse])
def list_entitlements(
    system_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Entitlement)
    if system_id:
        query = query.filter(Entitlement.system_id == system_id)
    return query.all()

@router.get("/executions", response_model=List[WorkflowExecutionResponse])
def list_executions(
    skip: int = 0,
    limit: int = 50,
    status_filter: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(WorkflowExecution)
    if status_filter:
        query = query.filter(WorkflowExecution.status == status_filter)
    return query.order_by(WorkflowExecution.started_at.desc()).offset(skip).limit(limit).all()

@router.get("/executions/{execution_id}", response_model=WorkflowExecutionResponse)
def get_execution_details(
    execution_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    execution = db.query(WorkflowExecution).filter(WorkflowExecution.id == execution_id).first()
    if not execution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ejecución no encontrada")
    return execution

@router.post("/retry/{execution_id}", response_model=WorkflowExecutionResponse)
@router.post("/executions/{execution_id}/retry", response_model=WorkflowExecutionResponse)
def retry_execution(
    execution_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    execution = db.query(WorkflowExecution).filter(WorkflowExecution.id == execution_id).first()
    if not execution or not execution.hr_event_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ejecución o evento asociado no encontrado")

    execution.retry_count += 1
    execution.status = "RETRYING"
    db.commit()

    return JMLEngine.process_event(db, execution.hr_event_id, operator_user=current_user)

@router.post("/reconcile")
@router.post("/reconciliation/scan")
def trigger_reconciliation(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    return ReconciliationService.run_reconciliation(db, operator_user=current_user)

