from typing import Optional, List, Dict, Any
from pydantic import BaseModel

class AIAnomalyDetectionRequest(BaseModel):
    window_days: int = 30
    sensitivity: str = "medium"  # low, medium, high

class AIAnomalyItem(BaseModel):
    anomaly_id: str
    category: str
    severity: str
    description: str
    evidence: Dict[str, Any]
    recommended_action: str

class AIAnomalyResponse(BaseModel):
    detected_count: int
    analyzed_records: int
    anomalies: List[AIAnomalyItem]
    analysis_summary: str
    disclaimer: str = "Nota de Ciberseguridad: Las recomendaciones de IA son informativas y no modifican privilegios de forma automática."

class AIIncidentSummaryRequest(BaseModel):
    incident_id: str

class AIIncidentSummaryResponse(BaseModel):
    incident_id: str
    root_cause_analysis: str
    recommended_mitigation: str
    preventive_measures: List[str]

class AIAssistantQueryRequest(BaseModel):
    query: str
    context_type: Optional[str] = "GENERAL"  # GENERAL, AUDIT_ISO27001, PLAYBOOKS, RESIDUAL_RISK

class AIAssistantQueryResponse(BaseModel):
    query: str
    answer: str
    citations: List[str] = []
    confidence: float = 0.95

