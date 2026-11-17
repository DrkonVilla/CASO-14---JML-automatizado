from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.ai import (
    AIAnomalyDetectionRequest, AIAnomalyResponse,
    AIIncidentSummaryRequest, AIIncidentSummaryResponse,
    AIAssistantQueryRequest, AIAssistantQueryResponse
)
from app.services.ai_service import AISecurityService
from app.api.deps import get_current_user
from app.models.auth import User

router = APIRouter()

@router.get("/status")
def get_ai_status(
    current_user: User = Depends(get_current_user)
):
    return AISecurityService.get_ai_system_status()

@router.post("/anomalies", response_model=AIAnomalyResponse)
def detect_anomalies(
    req: AIAnomalyDetectionRequest = AIAnomalyDetectionRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return AISecurityService.detect_anomalies(db, window_days=req.window_days)

@router.post("/incident-summary", response_model=AIIncidentSummaryResponse)
def summarize_incident(
    req: AIIncidentSummaryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return AISecurityService.summarize_incident(db, incident_id=req.incident_id)

@router.post("/assistant-query", response_model=AIAssistantQueryResponse)
def query_assistant(
    req: AIAssistantQueryRequest,
    current_user: User = Depends(get_current_user)
):
    return AISecurityService.answer_assistant_query(query=req.query, context_type=req.context_type)

