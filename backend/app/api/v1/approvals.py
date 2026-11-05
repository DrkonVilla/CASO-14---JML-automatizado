from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.governance import ApprovalCreate, ApprovalDecision, ApprovalResponse
from app.models.governance import ApprovalRequest
from app.services.approval_service import ApprovalService
from app.api.deps import get_current_user
from app.models.auth import User

router = APIRouter()

@router.get("/", response_model=List[ApprovalResponse])
def list_approvals(
    status_filter: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(ApprovalRequest)
    if status_filter:
        query = query.filter(ApprovalRequest.status == status_filter)
    return query.order_by(ApprovalRequest.requested_at.desc()).all()

@router.post("/", response_model=ApprovalResponse)
def create_approval_request(
    app_in: ApprovalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return ApprovalService.create_request(
        db=db,
        title=app_in.title,
        justification=app_in.justification,
        request_type=app_in.request_type,
        requester=current_user,
        hr_event_id=app_in.hr_event_id,
        entitlements_requested=app_in.entitlements_requested
    )

@router.post("/{approval_id}/decision", response_model=ApprovalResponse)
def decide_approval(
    approval_id: str,
    decision_in: ApprovalDecision,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return ApprovalService.decide_request(
        db=db,
        request_id=approval_id,
        decision=decision_in.decision,
        reason=decision_in.reason,
        approver=current_user
    )

