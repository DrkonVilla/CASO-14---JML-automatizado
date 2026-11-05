from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.incidents import IncidentCreate, IncidentUpdate, IncidentResponse
from app.models.incidents import SecurityIncident
from app.api.deps import get_current_user
from app.services.audit_service import AuditService
from app.models.auth import User
import uuid

router = APIRouter()

@router.get("/", response_model=List[IncidentResponse])
def list_incidents(
    skip: int = 0,
    limit: int = 50,
    severity: Optional[str] = None,
    status_filter: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(SecurityIncident)
    if severity:
        query = query.filter(SecurityIncident.severity == severity)
    if status_filter:
        query = query.filter(SecurityIncident.status == status_filter)
    return query.order_by(SecurityIncident.created_at.desc()).offset(skip).limit(limit).all()

@router.post("/", response_model=IncidentResponse)
def create_incident(
    inc_in: IncidentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    incident = SecurityIncident(
        incident_number=f"INC-{uuid.uuid4().hex[:8].upper()}",
        title=inc_in.title,
        description=inc_in.description,
        severity=inc_in.severity,
        status="OPEN",
        affected_system=inc_in.affected_system,
        affected_employee_id=inc_in.affected_employee_id,
        correlation_id=inc_in.correlation_id,
        technical_details=inc_in.technical_details
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)

    AuditService.log_action(
        db=db,
        action="CREATE_INCIDENT",
        resource="INCIDENTS",
        user=current_user,
        resource_id=incident.id,
        details={"incident_number": incident.incident_number, "severity": incident.severity}
    )
    return incident

@router.put("/{incident_id}", response_model=IncidentResponse)
def update_incident(
    incident_id: str,
    inc_update: IncidentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    incident = db.query(SecurityIncident).filter(SecurityIncident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incidente no encontrado")

    update_dict = inc_update.model_dump(exclude_unset=True)
    for field, val in update_dict.items():
        setattr(incident, field, val)

    if inc_update.status in ("RESOLVED", "CLOSED") and not incident.resolved_at:
        incident.resolved_at = datetime.utcnow()

    db.commit()
    db.refresh(incident)

    AuditService.log_action(
        db=db,
        action="UPDATE_INCIDENT",
        resource="INCIDENTS",
        user=current_user,
        resource_id=incident.id,
        details=update_dict
    )
    return incident

