from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.governance import ApprovalRequest
from app.models.auth import User
from app.models.hr import HREvent
from app.services.audit_service import AuditService

class ApprovalService:
    @staticmethod
    def create_request(
        db: Session,
        title: str,
        justification: str,
        request_type: str,
        requester: User,
        hr_event_id: Optional[str] = None,
        entitlements_requested: Optional[List[Dict[str, Any]]] = None,
        validity_hours: int = 48
    ) -> ApprovalRequest:
        req = ApprovalRequest(
            title=title,
            justification=justification,
            request_type=request_type,
            requester_id=requester.id,
            hr_event_id=hr_event_id,
            entitlements_requested=entitlements_requested,
            status="PENDING",
            requested_at=datetime.utcnow(),
            valid_until=datetime.utcnow() + timedelta(hours=validity_hours)
        )
        db.add(req)
        db.commit()
        db.refresh(req)

        AuditService.log_action(
            db=db,
            action="CREATE_APPROVAL_REQUEST",
            resource="APPROVALS",
            user=requester,
            resource_id=req.id,
            details={"title": title, "request_type": request_type}
        )
        return req

    @staticmethod
    def decide_request(
        db: Session,
        request_id: str,
        decision: str,  # APPROVED or REJECTED
        reason: str,
        approver: User
    ) -> ApprovalRequest:
        req = db.query(ApprovalRequest).filter(ApprovalRequest.id == request_id).first()
        if not req:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Solicitud de aprobación no encontrada")
        
        if req.status != "PENDING":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"La solicitud ya se encuentra en estado {req.status}")

        # Segregation of Duties: Prevent self-approval
        if req.requester_id == approver.id and not approver.is_superuser:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Violación de Segregación de Funciones: No se permite la autoaprobación de solicitudes privilegiadas"
            )

        if decision not in ("APPROVED", "REJECTED"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Decisión inválida. Use APPROVED o REJECTED")

        req.status = decision
        req.approver_id = approver.id
        req.decision_reason = reason
        req.decided_at = datetime.utcnow()

        db.commit()
        db.refresh(req)

        AuditService.log_action(
            db=db,
            action=f"APPROVAL_{decision}",
            resource="APPROVALS",
            user=approver,
            resource_id=req.id,
            details={"decision": decision, "reason": reason}
        )
        return req

