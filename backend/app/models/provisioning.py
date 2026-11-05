import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, JSON, Integer, Float
from sqlalchemy.orm import relationship
from app.database import Base

class ConnectedSystem(Base):
    __tablename__ = "connected_systems"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False, index=True)
    system_type = Column(String(50), nullable=False)  # ENTRA_ID, ACTIVE_DIRECTORY, GOOGLE_WORKSPACE, GENERIC_LDAP, SAAS_REST
    description = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_simulated = Column(Boolean, default=True, nullable=False)
    connection_config = Column(JSON, nullable=True)  # URLs, tenant IDs, endpoints (non-sensitive)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_sync = Column(DateTime, nullable=True)

    accounts = relationship("Account", back_populates="system", cascade="all, delete-orphan")
    entitlements = relationship("Entitlement", back_populates="system", cascade="all, delete-orphan")
    provisioning_logs = relationship("ProvisioningLog", back_populates="system")

class Entitlement(Base):
    __tablename__ = "entitlements"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    system_id = Column(String(36), ForeignKey("connected_systems.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(150), nullable=False, index=True)
    entitlement_type = Column(String(50), default="GROUP", nullable=False)  # GROUP, ROLE, LICENSE, DIRECTORY_ROLE
    description = Column(String(255), nullable=True)
    risk_level = Column(String(20), default="LOW", nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    requires_approval = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    system = relationship("ConnectedSystem", back_populates="entitlements")
    account_entitlements = relationship("AccountEntitlement", back_populates="entitlement")

class Account(Base):
    __tablename__ = "accounts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = Column(String(36), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True, index=True)
    system_id = Column(String(36), ForeignKey("connected_systems.id", ondelete="CASCADE"), nullable=False, index=True)
    account_identifier = Column(String(255), nullable=False, index=True)  # e.g., UPN / email / username
    
    status = Column(String(30), default="ACTIVE", nullable=False, index=True)  # ACTIVE, SUSPENDED, DELETED, ORPHAN
    is_privileged = Column(Boolean, default=False, nullable=False)
    last_reconciliation_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    employee = relationship("Employee", back_populates="accounts")
    system = relationship("ConnectedSystem", back_populates="accounts")
    entitlements = relationship("AccountEntitlement", back_populates="account", cascade="all, delete-orphan")
    provisioning_logs = relationship("ProvisioningLog", back_populates="account")

class AccountEntitlement(Base):
    __tablename__ = "account_entitlements"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    account_id = Column(String(36), ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    entitlement_id = Column(String(36), ForeignKey("entitlements.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(30), default="ACTIVE", nullable=False)  # ACTIVE, REVOKED, PENDING_REVOCATION
    assigned_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    revoked_at = Column(DateTime, nullable=True)
    assigned_by = Column(String(100), default="JML_AUTOMATION", nullable=False)

    account = relationship("Account", back_populates="entitlements")
    entitlement = relationship("Entitlement", back_populates="account_entitlements", lazy="joined")

class RoleEntitlementPolicy(Base):
    __tablename__ = "role_entitlement_policies"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    position_id = Column(String(36), ForeignKey("positions.id", ondelete="CASCADE"), nullable=True, index=True)
    department_id = Column(String(36), ForeignKey("departments.id", ondelete="CASCADE"), nullable=True, index=True)
    entitlement_id = Column(String(36), ForeignKey("entitlements.id", ondelete="CASCADE"), nullable=False, index=True)
    is_mandatory = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    position = relationship("Position")
    department = relationship("Department")
    entitlement = relationship("Entitlement")

class Playbook(Base):
    __tablename__ = "playbooks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(150), unique=True, nullable=False)
    code = Column(String(50), unique=True, nullable=False, index=True)
    event_type = Column(String(20), nullable=False, index=True)  # JOINER, MOVER, LEAVER, RECONCILE
    version = Column(String(20), default="1.0.0", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    description = Column(Text, nullable=True)
    requires_approval = Column(Boolean, default=False, nullable=False)
    workflow_definition = Column(JSON, nullable=True)  # JSON config of steps, conditions, system triggers
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class WorkflowExecution(Base):
    __tablename__ = "workflow_executions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    hr_event_id = Column(String(36), ForeignKey("hr_events.id", ondelete="SET NULL"), nullable=True, index=True)
    playbook_id = Column(String(36), ForeignKey("playbooks.id", ondelete="SET NULL"), nullable=True, index=True)
    correlation_id = Column(String(100), nullable=False, index=True)
    
    execution_engine = Column(String(50), default="N8N_ENGINE", nullable=False)  # N8N_ENGINE, INTERNAL_FALLBACK
    n8n_execution_id = Column(String(100), nullable=True, index=True)
    
    status = Column(String(30), default="RUNNING", nullable=False, index=True)  # RUNNING, SUCCESS, FAILED, RETRYING, CANCELLED
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    retry_count = Column(Integer, default=0, nullable=False)
    error_message = Column(Text, nullable=True)
    execution_data = Column(JSON, nullable=True)

    hr_event = relationship("HREvent", back_populates="workflow_executions")
    steps = relationship("WorkflowStep", back_populates="workflow_execution", cascade="all, delete-orphan")
    provisioning_logs = relationship("ProvisioningLog", back_populates="workflow_execution")

class WorkflowStep(Base):
    __tablename__ = "workflow_steps"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    workflow_execution_id = Column(String(36), ForeignKey("workflow_executions.id", ondelete="CASCADE"), nullable=False, index=True)
    step_number = Column(Integer, nullable=False)
    step_name = Column(String(150), nullable=False)
    target_system = Column(String(100), nullable=True)
    status = Column(String(30), default="SUCCESS", nullable=False)  # SUCCESS, FAILED, SKIPPED, PENDING
    input_payload = Column(JSON, nullable=True)
    output_payload = Column(JSON, nullable=True)
    error_details = Column(Text, nullable=True)
    executed_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    workflow_execution = relationship("WorkflowExecution", back_populates="steps")

class ProvisioningLog(Base):
    __tablename__ = "provisioning_log"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    workflow_execution_id = Column(String(36), ForeignKey("workflow_executions.id", ondelete="SET NULL"), nullable=True, index=True)
    system_id = Column(String(36), ForeignKey("connected_systems.id", ondelete="CASCADE"), nullable=False, index=True)
    account_id = Column(String(36), ForeignKey("accounts.id", ondelete="SET NULL"), nullable=True, index=True)
    
    action = Column(String(50), nullable=False, index=True)  # CREATE_ACCOUNT, DISABLE_ACCOUNT, REVOKE_SESSIONS, ADD_ENTITLEMENT, REMOVE_ENTITLEMENT
    status = Column(String(30), nullable=False)  # SUCCESS, FAILED, DRY_RUN
    details = Column(JSON, nullable=True)
    executed_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    correlation_id = Column(String(100), nullable=False, index=True)

    system = relationship("ConnectedSystem", back_populates="provisioning_logs")
    account = relationship("Account", back_populates="provisioning_logs")
    workflow_execution = relationship("WorkflowExecution", back_populates="provisioning_logs")

