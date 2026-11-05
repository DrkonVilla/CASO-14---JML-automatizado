from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.governance import AuditLog, ModuleAccessLog
from app.models.auth import User
from app.utils.logger import logger

class AuditService:
    @staticmethod
    def log_action(
        db: Session,
        action: str,
        resource: str,
        user: Optional[User] = None,
        username: Optional[str] = None,
        role_name: Optional[str] = None,
        resource_id: Optional[str] = None,
        status: str = "SUCCESS",
        ip_address: Optional[str] = None,
        session_id: Optional[str] = None,
        correlation_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> AuditLog:
        u_name = username or (user.username if user else "SYSTEM")
        r_name = role_name or (user.roles[0].name if user and user.roles else "N/A")
        u_id = user.id if user else None

        audit = AuditLog(
            user_id=u_id,
            username=u_name,
            role_name=r_name,
            action=action,
            resource=resource,
            resource_id=resource_id,
            status=status,
            ip_address=ip_address,
            session_id=session_id,
            correlation_id=correlation_id,
            details=details,
            timestamp=datetime.utcnow()
        )
        db.add(audit)
        try:
            db.commit()
            db.refresh(audit)
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to record audit log: {str(e)}")
        return audit

    @staticmethod
    def log_module_access(
        db: Session,
        module_name: str,
        action: str,
        user: Optional[User] = None,
        session_id: Optional[str] = None,
        duration_seconds: int = 0,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> ModuleAccessLog:
        log = ModuleAccessLog(
            user_id=user.id if user else None,
            session_id=session_id,
            module_name=module_name,
            action=action,
            duration_seconds=duration_seconds,
            ip_address=ip_address,
            user_agent=user_agent,
            timestamp=datetime.utcnow()
        )
        db.add(log)
        try:
            db.commit()
            db.refresh(log)
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to record module access log: {str(e)}")
        return log

