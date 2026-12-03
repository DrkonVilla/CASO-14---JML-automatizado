from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.ai import (
    AIAnomalyDetectionRequest, AIAnomalyResponse,
    AIIncidentSummaryRequest, AIIncidentSummaryResponse,
    AIAssistantQueryRequest, AIAssistantQueryResponse,
    AIVoiceCommandRequest
)
from app.services.ai_service import AISecurityService
from app.services.audit_service import AuditService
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
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    response = AISecurityService.answer_assistant_query(
        query=req.query,
        context_type=req.context_type or "GENERAL",
        language=req.language or "es",
        input_mode=req.input_mode or "text",
        current_theme=req.current_theme or "dark"
    )

    action_name = "AI_VOICE_COMMAND" if (req.input_mode or "").lower() == "voice" else "AI_CHAT_QUERY"
    AuditService.log_action(
        db=db,
        action=action_name,
        resource="AI_ASSISTANT_GEMINI",
        user=current_user,
        status="SUCCESS",
        ip_address=request.client.host if request.client else None,
        session_id=request.headers.get("x-session-id"),
        correlation_id=request.headers.get("x-correlation-id"),
        details={
            "query": req.query[:300],
            "input_mode": req.input_mode,
            "language": req.language,
            "provider": response.provider,
            "ui_actions": [a.model_dump() for a in response.ui_actions]
        }
    )
    return response


@router.post("/voice-command", response_model=AIAssistantQueryResponse)
def process_voice_command(
    req: AIVoiceCommandRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Universal browser-agnostic voice endpoint (works in Brave, Chrome, Edge, Firefox, Safari).
    Accepts MediaRecorder audio in base64, transcribes + interprets with Google Gemini multimodal,
    executes safe UI actions, and records the command in the ISO 27001 audit log.
    """
    response = AISecurityService.process_voice_command(
        audio_base64=req.audio_base64,
        mime_type=req.mime_type or "audio/webm",
        language=req.language or "es",
        current_theme=req.current_theme or "dark",
        fallback_transcript=req.fallback_transcript
    )

    AuditService.log_action(
        db=db,
        action="AI_VOICE_COMMAND",
        resource="AI_ASSISTANT_GEMINI_AUDIO",
        user=current_user,
        status="SUCCESS",
        ip_address=request.client.host if request.client else None,
        session_id=request.headers.get("x-session-id"),
        correlation_id=request.headers.get("x-correlation-id"),
        details={
            "transcript": response.query[:300],
            "mime_type": req.mime_type,
            "language": req.language,
            "provider": response.provider,
            "ui_actions": [a.model_dump() for a in response.ui_actions]
        }
    )
    return response

