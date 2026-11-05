from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel

class ReportGenerationRequest(BaseModel):
    report_type: str  # JML_EXECUTIVE, ORPHAN_ACCOUNTS, RESIDUAL_ACCESS, AUDIT_SUMMARY, SLA_METRICS
    file_format: str  # PDF, DOCX, XLSX
    title: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None

class ReportResponse(BaseModel):
    id: str
    report_title: str
    report_type: str
    file_format: str
    file_path: str
    file_size_bytes: int
    generated_by: str
    parameters: Optional[Dict[str, Any]] = None
    created_at: datetime
    download_url: Optional[str] = None

    class Config:
        from_attributes = True

