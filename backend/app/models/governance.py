import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, JSON, Integer
from sqlalchemy.orm import relationship
from app.database import Base

class ApprovalRequest(Base):
    __tablename__ = "approval_requests"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    hr_event_id = Column(String(36), ForeignKey("hr_events.id", ondelete="CASCADE"), nullable=True, index=True)
    request_type = Column(String(50), nullable=False, index=True)  # JOINER_APPROVAL, MOVER_PRIVILEGE_CHANGE, LEAVER_EXCEPTION
    title = Column(String(200), nullable=False)
    justification = Column(Text, nullable=False)
    
    requester_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    approver_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    
    status = Column(String(30), default="PENDING", nullable=False, index=True)  # PENDING, APPROVED, REJECTED, EXPIRED
    decision_reason = Column(Text, nullable=True)
    requested_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    decided_at = Column(DateTime, nullable=True)
    valid_until = Column(DateTime, nullable=True)
    
    entitlements_requested = Column(JSON, nullable=True)  # List of entitlement IDs or details
    
    hr_event = relationship("HREvent", back_populates="approval_requests")
    requester = relationship("User", foreign_keys=[requester_id])
    approver = relationship("User", foreign_keys=[approver_id])

class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    username = Column(String(100), nullable=True)
    role_name = Column(String(100), nullable=True)
    
    action = Column(String(100), nullable=False, index=True)  # LOGIN, LOGOUT, CREATE_USER, APPROVE_REQUEST, EXECUTE_JML, etc.
    resource = Column(String(100), nullable=False, index=True)  # USERS, EMPLOYEES, PLAYBOOKS, ACCOUNTS
    resource_id = Column(String(100), nullable=True)
    
    status = Column(String(30), default="SUCCESS", nullable=False)  # SUCCESS, FAILURE, WARNING
    ip_address = Column(String(45), nullable=True)
    session_id = Column(String(255), nullable=True, index=True)
    correlation_id = Column(String(100), nullable=True, index=True)
    
    details = Column(JSON, nullable=True)  # State before/after or technical context
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="audit_logs")

class ModuleAccessLog(Base):
    __tablename__ = "module_access_log"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    session_id = Column(String(255), nullable=True, index=True)
    module_name = Column(String(100), nullable=False, index=True)  # dashboard, employees, provisioning, audit, incidents, reports, ai
    action = Column(String(20), nullable=False)  # ENTER, EXIT
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    duration_seconds = Column(Integer, default=0, nullable=False)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(Text, nullable=True)

    user = relationship("User", back_populates="module_access_logs")

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    recipient_email = Column(String(255), nullable=True, index=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(50), default="SECURITY_ALERT", nullable=False)  # JML_SUCCESS, JML_FAILURE, APPROVAL_PENDING, SECURITY_ALERT
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

class ReportHistory(Base):
    __tablename__ = "report_history"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    report_title = Column(String(200), nullable=False)
    report_type = Column(String(50), nullable=False, index=True)  # JML_EXECUTIVE, ORPHAN_ACCOUNTS, RESIDUAL_ACCESS, AUDIT_SUMMARY, SLA_PERFORMANCE
    file_format = Column(String(10), nullable=False)  # PDF, DOCX, XLSX
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer, default=0)
    generated_by = Column(String(100), nullable=False)
    parameters = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

