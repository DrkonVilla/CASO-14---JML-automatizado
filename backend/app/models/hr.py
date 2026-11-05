import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, Boolean, DateTime, Date, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.database import Base

class Department(Base):
    __tablename__ = "departments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(255), nullable=True)
    manager_id = Column(String(36), ForeignKey("employees.id", use_alter=True, name="fk_department_manager"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    employees = relationship("Employee", back_populates="department", foreign_keys="Employee.department_id")
    positions = relationship("Position", back_populates="department")

class Position(Base):
    __tablename__ = "positions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = Column(String(50), unique=True, nullable=False, index=True)
    title = Column(String(100), nullable=False)
    department_id = Column(String(36), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    department = relationship("Department", back_populates="positions")
    employees = relationship("Employee", back_populates="position")

class Employee(Base):
    __tablename__ = "employees"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_number = Column(String(50), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    personal_email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    national_id = Column(String(50), unique=True, nullable=False, index=True)  # DNI/CURP/SSN
    
    status = Column(String(30), default="ACTIVE", nullable=False, index=True)  # ACTIVE, PENDING_JOIN, MOVED, TERMINATED
    hire_date = Column(Date, nullable=False)
    termination_date = Column(Date, nullable=True)
    
    department_id = Column(String(36), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
    position_id = Column(String(36), ForeignKey("positions.id", ondelete="SET NULL"), nullable=True)
    manager_id = Column(String(36), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    location = Column(String(100), default="Sede Central", nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    department = relationship("Department", back_populates="employees", foreign_keys=[department_id])
    position = relationship("Position", back_populates="employees")
    manager = relationship("Employee", remote_side=[id], backref="subordinates")
    accounts = relationship("Account", back_populates="employee", cascade="all, delete-orphan")
    hr_events = relationship("HREvent", back_populates="employee", cascade="all, delete-orphan")

class HREvent(Base):
    __tablename__ = "hr_events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    event_type = Column(String(20), nullable=False, index=True)  # JOINER, MOVER, LEAVER
    employee_id = Column(String(36), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    
    effective_date = Column(Date, nullable=False, index=True)
    status = Column(String(30), default="PENDING", nullable=False, index=True)  # PENDING, APPROVED, IN_PROGRESS, COMPLETED, FAILED, SCHEDULED
    
    idempotency_key = Column(String(100), unique=True, nullable=False, index=True)
    correlation_id = Column(String(100), nullable=False, index=True)
    
    source = Column(String(50), default="HR_PORTAL", nullable=False)  # HR_PORTAL, CSV_IMPORT, N8N_WEBHOOK, API
    payload = Column(JSON, nullable=True)  # Detailed input data (e.g., target department/position for MOVER)
    result_summary = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    processed_at = Column(DateTime, nullable=True)
    
    employee = relationship("Employee", back_populates="hr_events")
    workflow_executions = relationship("WorkflowExecution", back_populates="hr_event")
    approval_requests = relationship("ApprovalRequest", back_populates="hr_event")

