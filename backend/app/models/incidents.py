import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.database import Base

class SecurityIncident(Base):
    __tablename__ = "security_incidents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    incident_number = Column(String(50), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String(20), default="MEDIUM", nullable=False, index=True)  # CRITICAL, HIGH, MEDIUM, LOW
    status = Column(String(30), default="OPEN", nullable=False, index=True)  # OPEN, IN_TRIAGE, MITIGATED, RESOLVED, CLOSED
    
    affected_system = Column(String(100), nullable=True, index=True)
    affected_employee_id = Column(String(36), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    correlation_id = Column(String(100), nullable=True, index=True)
    
    technical_details = Column(JSON, nullable=True)
    resolution_notes = Column(Text, nullable=True)
    
    assigned_to_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    resolved_at = Column(DateTime, nullable=True)

    assigned_to = relationship("User", foreign_keys=[assigned_to_id])
    affected_employee = relationship("Employee", foreign_keys=[affected_employee_id])

