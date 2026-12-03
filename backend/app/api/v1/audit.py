from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.governance import (
    AuditLogResponse, ModuleAccessLogCreate, ModuleAccessLogResponse, UIEventLogCreate
)
from app.models.governance import AuditLog, ModuleAccessLog
from app.api.deps import get_current_user
from app.services.audit_service import AuditService
from app.models.auth import User

router = APIRouter()

@router.get("/logs", response_model=List[AuditLogResponse])
def get_audit_logs(
    skip: int = 0,
    limit: int = 100,
    action: Optional[str] = None,
    resource: Optional[str] = None,
    user_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(AuditLog)
    if action:
        query = query.filter(AuditLog.action == action)
    if resource:
        query = query.filter(AuditLog.resource == resource)
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)
    return query.order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()

@router.post("/navigation", response_model=ModuleAccessLogResponse)
def record_navigation_access(
    access_in: ModuleAccessLogCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session_id = request.headers.get("x-session-id")
    ip_addr = request.client.host if request.client else access_in.ip_address
    user_agent = request.headers.get("user-agent") or access_in.user_agent

    log = AuditService.log_module_access(
        db=db,
        module_name=access_in.module_name,
        action=access_in.action,
        user=current_user,
        session_id=session_id,
        duration_seconds=access_in.duration_seconds,
        ip_address=ip_addr,
        user_agent=user_agent
    )
    return log

@router.get("/module-access", response_model=List[ModuleAccessLogResponse])
def get_module_access_history(
    skip: int = 0,
    limit: int = 100,
    module_name: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(ModuleAccessLog)
    if module_name:
        query = query.filter(ModuleAccessLog.module_name == module_name)
    return query.order_by(ModuleAccessLog.timestamp.desc()).offset(skip).limit(limit).all()

@router.post("/ui-event", response_model=AuditLogResponse)
def record_ui_event(
    event_in: UIEventLogCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Records auditable frontend UI/UX preference or voice command events (ISO 27001 A.8.15)."""
    session_id = request.headers.get("x-session-id")
    correlation_id = request.headers.get("x-correlation-id")
    ip_addr = request.client.host if request.client else None

    return AuditService.log_action(
        db=db,
        action=event_in.action,
        resource=event_in.resource,
        user=current_user,
        status=event_in.status,
        ip_address=ip_addr,
        session_id=session_id,
        correlation_id=correlation_id,
        details=event_in.details or {}
    )

