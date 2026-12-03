from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel

class ApprovalCreate(BaseModel):
    hr_event_id: Optional[str] = None
    request_type: str
    title: str
    justification: str
    entitlements_requested: Optional[List[Dict[str, Any]]] = None

class ApprovalDecision(BaseModel):
    decision: str  # APPROVED, REJECTED
    reason: str

class ApprovalResponse(BaseModel):
    id: str
    hr_event_id: Optional[str] = None
    request_type: str
    title: str
    justification: str
    requester_id: Optional[str] = None
    approver_id: Optional[str] = None
    status: str
    decision_reason: Optional[str] = None
    requested_at: datetime
    decided_at: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    entitlements_requested: Optional[List[Dict[str, Any]]] = None

    class Config:
        from_attributes = True

class AuditLogResponse(BaseModel):
    id: str
    user_id: Optional[str] = None
    username: Optional[str] = None
    role_name: Optional[str] = None
    action: str
    resource: str
    resource_id: Optional[str] = None
    status: str
    ip_address: Optional[str] = None
    session_id: Optional[str] = None
    correlation_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime

    class Config:
        from_attributes = True

class ModuleAccessLogCreate(BaseModel):
    module_name: str
    action: str  # ENTER, EXIT
    duration_seconds: int = 0
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

class UIEventLogCreate(BaseModel):
    action: str  # THEME_CHANGE, LANGUAGE_CHANGE, VOICE_COMMAND_EXECUTED, etc.
    resource: str = "UI_PREFERENCE"
    status: str = "SUCCESS"
    details: Optional[Dict[str, Any]] = None

class ModuleAccessLogResponse(BaseModel):
    id: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    module_name: str
    action: str
    timestamp: datetime
    duration_seconds: int
    ip_address: Optional[str] = None

    class Config:
        from_attributes = True

class NotificationResponse(BaseModel):
    id: str
    recipient_email: Optional[str] = None
    title: str
    message: str
    category: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True

