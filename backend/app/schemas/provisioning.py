from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel

class ConnectedSystemBase(BaseModel):
    name: str
    system_type: str
    description: Optional[str] = None
    is_active: bool = True
    is_simulated: bool = True
    connection_config: Optional[Dict[str, Any]] = None

class ConnectedSystemCreate(ConnectedSystemBase):
    pass

class ConnectedSystemResponse(ConnectedSystemBase):
    id: str
    created_at: datetime
    last_sync: Optional[datetime] = None

    class Config:
        from_attributes = True

class EntitlementBase(BaseModel):
    system_id: str
    name: str
    entitlement_type: str = "GROUP"
    description: Optional[str] = None
    risk_level: str = "LOW"
    requires_approval: bool = False

class EntitlementCreate(EntitlementBase):
    pass

class EntitlementResponse(EntitlementBase):
    id: str
    created_at: datetime
    system: Optional[ConnectedSystemResponse] = None

    class Config:
        from_attributes = True

class AccountEntitlementResponse(BaseModel):
    id: str
    account_id: str
    entitlement_id: str
    status: str
    assigned_at: datetime
    revoked_at: Optional[datetime] = None
    assigned_by: str
    entitlement: Optional[EntitlementResponse] = None

    class Config:
        from_attributes = True

class AccountBase(BaseModel):
    employee_id: Optional[str] = None
    system_id: str
    account_identifier: str
    status: str = "ACTIVE"
    is_privileged: bool = False

class AccountResponse(AccountBase):
    id: str
    last_reconciliation_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    system: Optional[ConnectedSystemResponse] = None
    entitlements: List[AccountEntitlementResponse] = []

    class Config:
        from_attributes = True

class PlaybookBase(BaseModel):
    name: str
    code: str
    event_type: str
    version: str = "1.0.0"
    is_active: bool = True
    description: Optional[str] = None
    requires_approval: bool = False
    workflow_definition: Optional[Dict[str, Any]] = None

class PlaybookCreate(PlaybookBase):
    pass

class PlaybookResponse(PlaybookBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class WorkflowStepResponse(BaseModel):
    id: str
    step_number: int
    step_name: str
    target_system: Optional[str] = None
    status: str
    input_payload: Optional[Dict[str, Any]] = None
    output_payload: Optional[Dict[str, Any]] = None
    error_details: Optional[str] = None
    executed_at: datetime

    class Config:
        from_attributes = True

class WorkflowExecutionResponse(BaseModel):
    id: str
    hr_event_id: Optional[str] = None
    playbook_id: Optional[str] = None
    correlation_id: str
    execution_engine: str
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    retry_count: int = 0
    error_message: Optional[str] = None
    steps: List[WorkflowStepResponse] = []

    class Config:
        from_attributes = True

class ProvisioningLogResponse(BaseModel):
    id: str
    system_id: str
    account_id: Optional[str] = None
    action: str
    status: str
    details: Optional[Dict[str, Any]] = None
    executed_at: datetime
    correlation_id: str

    class Config:
        from_attributes = True

