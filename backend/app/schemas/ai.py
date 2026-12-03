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

class UIAction(BaseModel):
    type: str  # SET_THEME, SET_LANGUAGE, NAVIGATE, RUN_ANOMALY_SCAN
    value: str
    label: Optional[str] = None

class AIAssistantQueryRequest(BaseModel):
    query: str
    context_type: Optional[str] = "GENERAL"  # GENERAL, AUDIT_ISO27001, PLAYBOOKS, RESIDUAL_RISK, UI_COMMAND
    language: Optional[str] = "es"  # es, en
    input_mode: Optional[str] = "text"  # text, voice
    current_theme: Optional[str] = "dark"  # dark, light

class AIVoiceCommandRequest(BaseModel):
    audio_base64: str
    mime_type: str = "audio/webm"
    language: Optional[str] = "es"
    current_theme: Optional[str] = "dark"
    fallback_transcript: Optional[str] = None

class AIAssistantQueryResponse(BaseModel):
    query: str
    answer: str
    citations: List[str] = []
    confidence: float = 0.95
    ui_actions: List[UIAction] = []
    provider: str = "Gemini"
    spoken_summary: Optional[str] = None

