from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel

class IncidentCreate(BaseModel):
    title: str
    description: str
    severity: str = "MEDIUM"  # CRITICAL, HIGH, MEDIUM, LOW
    affected_system: Optional[str] = None
    affected_employee_id: Optional[str] = None
    correlation_id: Optional[str] = None
    technical_details: Optional[Dict[str, Any]] = None

class IncidentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    severity: Optional[str] = None
    status: Optional[str] = None
    resolution_notes: Optional[str] = None
    assigned_to_id: Optional[str] = None

class IncidentResponse(BaseModel):
    id: str
    incident_number: str
    title: str
    description: str
    severity: str
    status: str
    affected_system: Optional[str] = None
    affected_employee_id: Optional[str] = None
    correlation_id: Optional[str] = None
    technical_details: Optional[Dict[str, Any]] = None
    resolution_notes: Optional[str] = None
    assigned_to_id: Optional[str] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True

