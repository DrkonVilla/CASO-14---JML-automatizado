import base64
import json
import os
import re
import unicodedata
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.orm import Session

from app.models.hr import HREvent, Employee
from app.models.provisioning import WorkflowExecution, Account
from app.models.incidents import SecurityIncident
from app.schemas.ai import (
    AIAnomalyItem, AIAnomalyResponse, AIIncidentSummaryResponse,
    AIAssistantQueryResponse, UIAction
)
from app.config import settings
from app.utils.logger import logger

try:
    from google import genai
    from google.genai import types as genai_types
    GEMINI_SDK_AVAILABLE = True
except ImportError:
    genai = None
    genai_types = None
    GEMINI_SDK_AVAILABLE = False

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    httpx = None
    HTTPX_AVAILABLE = False

try:
    import langchain
    from langchain_core.prompts import PromptTemplate
    try:
        from langchain_groq import ChatGroq
        GROQ_AVAILABLE = True
    except ImportError:
        GROQ_AVAILABLE = False
    try:
        from langchain_openai import ChatOpenAI
        OPENAI_AVAILABLE = True
    except ImportError:
        OPENAI_AVAILABLE = False
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    GROQ_AVAILABLE = False
    OPENAI_AVAILABLE = False


ALLOWED_UI_ACTION_TYPES = {"SET_THEME", "SET_LANGUAGE", "NAVIGATE", "RUN_ANOMALY_SCAN"}
ALLOWED_ROUTES = {
    "/dashboard",
    "/employees",
    "/hr-events",
    "/approvals",
    "/playbooks",
    "/integrations",
    "/audit",
    "/incidents",
    "/reports",
    "/ai-assistant",
}


def _normalize_text(text: str) -> str:
    """Lowercases and removes diacritics for robust Spanish/English command matching."""
    nfkd = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(c for c in nfkd if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", stripped.lower()).strip()


class AISecurityService:
    _last_gemini_error: Optional[str] = None
    _cached_gemini_models: Optional[List[str]] = None

    @staticmethod
    def _get_candidate_gemini_models() -> List[str]:
        """
        Builds ordered candidate Gemini models prioritizing current active models
        (gemini-3.5-flash-lite, gemini-3.8-flash) and optionally discovering live models
        available to this API key via the Models API.
        """
        base = [
            "gemini-3.5-flash-lite",
            "gemini-3.8-flash",
            "gemini-3.5-flash",
            "gemini-3.0-flash",
            "gemini-2.5-flash",
        ]
        ordered: List[str] = []
        # Prefer configured model first UNLESS it's a known deprecated 2.x default while newer 3.x models exist
        cfg = (settings.GEMINI_MODEL or "").strip()
        if cfg and not cfg.startswith(("gemini-2.0-", "gemini-2.5-")):
            ordered.append(cfg)
        for m in base:
            if m not in ordered:
                ordered.append(m)
        if cfg and cfg not in ordered:
            ordered.append(cfg)

        # Append dynamically discovered flash models for this key (cached once)
        if AISecurityService._cached_gemini_models is None and AISecurityService._has_valid_gemini_key():
            discovered: List[str] = []
            try:
                if GEMINI_SDK_AVAILABLE and genai is not None:
                    client = genai.Client(api_key=settings.GEMINI_API_KEY.strip())
                    for model_obj in client.models.list():
                        m_name = str(getattr(model_obj, "name", "") or "").replace("models/", "")
                        if "gemini" in m_name and "flash" in m_name and "embedding" not in m_name:
                            discovered.append(m_name)
                elif HTTPX_AVAILABLE and httpx is not None:
                    with httpx.Client(timeout=8.0) as client:
                        r = client.get(
                            "https://generativelanguage.googleapis.com/v1beta/models",
                            headers={"x-goog-api-key": settings.GEMINI_API_KEY.strip()},
                        )
                        if r.status_code == 200:
                            for item in r.json().get("models", []):
                                m_name = str(item.get("name", "")).replace("models/", "")
                                methods = item.get("supportedGenerationMethods", [])
                                if "gemini" in m_name and "flash" in m_name and "generateContent" in methods:
                                    discovered.append(m_name)
            except Exception as e:
                logger.warning(f"Gemini model auto-discovery skipped: {e}")
            AISecurityService._cached_gemini_models = discovered[:6]

        for dm in (AISecurityService._cached_gemini_models or []):
            if dm not in ordered:
                ordered.append(dm)
        return ordered

    @staticmethod
    def _parse_json_safely(raw_text: str) -> Optional[Dict[str, Any]]:
        """Parses JSON even if the model wraps it in markdown ```json ... ``` fences."""
        cleaned = (raw_text or "").strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\s*```$", "", cleaned).strip()
        try:
            data = json.loads(cleaned)
            return data if isinstance(data, dict) else None
        except Exception:
            match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
            if match:
                try:
                    data = json.loads(match.group(0))
                    return data if isinstance(data, dict) else None
                except Exception:
                    return None
            return None

    @staticmethod
    def detect_anomalies(db: Session, window_days: int = 30) -> AIAnomalyResponse:
        """
        Analyzes historical JML events and provisioning executions to flag anomalous patterns:
        - Frequent successive MOVER events for the same employee.
        - LEAVER events with active privileged accounts remaining.
        - High volume of failed provisioning executions.
        Strict Guardrail: AI outputs analytical alerts only; never alters permissions.
        """
        cutoff = datetime.utcnow() - timedelta(days=window_days)
        events = db.query(HREvent).filter(HREvent.created_at >= cutoff).all()
        executions = db.query(WorkflowExecution).filter(WorkflowExecution.started_at >= cutoff).all()

        anomalies: List[AIAnomalyItem] = []

        # 1. Check for rapid repeated role modifications (Privilege Creep risk)
        mover_counts: Dict[str, int] = {}
        for ev in events:
            if ev.event_type == "MOVER":
                mover_counts[ev.employee_id] = mover_counts.get(ev.employee_id, 0) + 1

        for emp_id, count in mover_counts.items():
            if count >= 3:
                emp = db.query(Employee).filter(Employee.id == emp_id).first()
                name = f"{emp.first_name} {emp.last_name}" if emp else emp_id
                anomalies.append(AIAnomalyItem(
                    anomaly_id=f"ANOM-CREEP-{emp_id[:6]}",
                    category="ACUMULACION_DE_PRIVILEGIOS",
                    severity="HIGH",
                    description=f"El colaborador {name} registró {count} eventos MOVER en los últimos {window_days} días.",
                    evidence={"employee_id": emp_id, "mover_count": count},
                    recommended_action="Ejecutar revisión manual de derechos residuales según ISO 27001 A.5.18."
                ))

        # 2. Check for recurrent provisioning failures
        failed_execs = [ex for ex in executions if ex.status == "FAILED"]
        if len(failed_execs) >= 3:
            anomalies.append(AIAnomalyItem(
                anomaly_id="ANOM-FAIL-EXEC-01",
                category="DISRUPCION_OPERATIVA",
                severity="MEDIUM",
                description=f"Se detectaron {len(failed_execs)} ejecuciones fallidas en el motor de aprovisionamiento.",
                evidence={"failed_count": len(failed_execs)},
                recommended_action="Auditar conectividad con proveedores IAM y verificar credenciales de servicio."
            ))

        # 3. Check for terminated employees with residual accounts
        terminated_with_accounts = db.query(Employee).filter(Employee.status == "TERMINATED").all()
        for emp in terminated_with_accounts:
            active_accs = [a for a in emp.accounts if a.status == "ACTIVE"]
            if active_accs:
                anomalies.append(AIAnomalyItem(
                    anomaly_id=f"ANOM-ZOMBIE-{emp.id[:6]}",
                    category="CUENTA_RESIDUAL_CRITICA",
                    severity="CRITICAL",
                    description=f"Colaborador {emp.first_name} {emp.last_name} figura desvinculado pero mantiene {len(active_accs)} cuenta(s) activa(s).",
                    evidence={"employee_id": emp.id, "active_accounts": [a.account_identifier for a in active_accs]},
                    recommended_action="Invocar inmediatamente el flujo de deshabilitación forzada (LEAVER) para revocar tokens y suspender acceso."
                ))

        summary = f"Análisis completado sobre {len(events)} eventos y {len(executions)} ejecuciones. Se detectaron {len(anomalies)} anomalías de seguridad."
        return AIAnomalyResponse(
            detected_count=len(anomalies),
            analyzed_records=len(events) + len(executions),
            anomalies=anomalies,
            analysis_summary=summary
        )

    @staticmethod
    def summarize_incident(db: Session, incident_id: str) -> AIIncidentSummaryResponse:
        incident = db.query(SecurityIncident).filter(SecurityIncident.id == incident_id).first()
        if not incident:
            raise ValueError(f"Incidente {incident_id} no encontrado")

        root_cause = (
            f"Fallo operacional detectado en sistema '{incident.affected_system or 'General'}' "
            f"relacionado con el correlativo {incident.correlation_id or 'N/A'}. "
            f"Detalles técnicos: {incident.technical_details or 'Excepción en ciclo de aprovisionamiento.'}"
        )
        mitigation = (
            "1. Aislar las cuentas afectadas.\n"
            "2. Verificar que ningún token activo permanezca en el proveedor.\n"
            "3. Ejecutar conciliación selectiva del colaborador."
        )
        preventive = [
            "Aplicar reintentos con backoff exponencial en n8n.",
            "Validar políticas de expiración en tokens de servicio de Microsoft Graph / Google Admin.",
            "Revisar reglas de bloqueo en cortafuegos perimetrales para LDAPS."
        ]

        return AIIncidentSummaryResponse(
            incident_id=incident.id,
            root_cause_analysis=root_cause,
            recommended_mitigation=mitigation,
            preventive_measures=preventive
        )

    @staticmethod
    def _has_valid_gemini_key() -> bool:
        key = (settings.GEMINI_API_KEY or "").strip()
        invalid_prefixes = ("your_", "TU_API_KEY", "PEGA_AQUI")
        return bool(key) and not any(key.startswith(p) for p in invalid_prefixes) and len(key) > 15

    @staticmethod
    def get_llm():
        """Factory method to instantiate secondary LLM (Groq or OpenAI) via LangChain."""
        groq_key = settings.GROQ_API_KEY or (
            settings.OPENAI_API_KEY if settings.OPENAI_API_KEY.startswith("gsk_") else ""
        )
        if groq_key and not groq_key.startswith("gsk_your_") and GROQ_AVAILABLE:
            model = settings.AI_MODEL if (settings.AI_MODEL and not settings.AI_MODEL.startswith("gpt-4") and not settings.AI_MODEL.startswith("gemini")) else "openai/gpt-oss-120b"
            try:
                llm = ChatGroq(
                    groq_api_key=groq_key,
                    model=model,
                    temperature=settings.AI_TEMPERATURE
                )
                return llm, f"LangChain + Groq API ({model})"
            except Exception as e:
                logger.warning(f"Error al inicializar ChatGroq: {e}")

        openai_key = settings.OPENAI_API_KEY
        if openai_key and len(openai_key) > 20 and not openai_key.startswith("sk-proj-optional") and not openai_key.startswith("sk_your_") and not openai_key.startswith("gsk_") and OPENAI_AVAILABLE:
            model = settings.AI_MODEL if settings.AI_MODEL.startswith("gpt-") else "gpt-4o-mini"
            try:
                llm = ChatOpenAI(
                    api_key=openai_key,
                    model=model,
                    temperature=settings.AI_TEMPERATURE
                )
                return llm, f"LangChain + OpenAI API ({model})"
            except Exception as e:
                logger.warning(f"Error al inicializar ChatOpenAI: {e}")

        return None, "Deterministic Bilingual RAG + UI Command Engine"

    @staticmethod
    def get_ai_system_status() -> Dict[str, Any]:
        """Returns the operational status of Gemini, LangChain, Voice, and UI Command capabilities."""
        gemini_ready = AISecurityService._has_valid_gemini_key()
        llm, secondary_mode = AISecurityService.get_llm()

        if gemini_ready:
            provider = "Google Gemini API"
            active_model = settings.GEMINI_MODEL
            mode = f"Google Gemini API ({settings.GEMINI_MODEL}) + Voice/UI Commands"
        elif llm is not None:
            provider = "Groq" if "Groq" in secondary_mode else "OpenAI"
            active_model = settings.AI_MODEL
            mode = secondary_mode
        else:
            provider = "Gemini Hybrid (Local Fallback)"
            active_model = settings.GEMINI_MODEL
            mode = "Deterministic Bilingual ISO 27001 + UI Voice Command Engine (set GEMINI_API_KEY for live Gemini)"

        return {
            "gemini_sdk_installed": GEMINI_SDK_AVAILABLE,
            "gemini_api_configured": gemini_ready,
            "gemini_model": settings.GEMINI_MODEL,
            "langchain_installed": LANGCHAIN_AVAILABLE,
            "langchain_version": getattr(langchain, "__version__", None) if LANGCHAIN_AVAILABLE else None,
            "ai_provider": provider,
            "llm_model": active_model,
            "api_key_configured": gemini_ready or (llm is not None),
            "operational_mode": mode,
            "voice_enabled": True,
            "supported_ui_commands": ["SET_THEME", "SET_LANGUAGE", "NAVIGATE", "RUN_ANOMALY_SCAN"],
            "last_gemini_error": AISecurityService._last_gemini_error,
            "zero_trust_guardrails": "ENFORCED (UI/UX preferences & advisory analytics only — zero autonomous IAM privilege mutation)"
        }

    @staticmethod
    def _extract_deterministic_ui_actions(query: str) -> List[UIAction]:
        """
        Deterministically extracts safe UI/UX actions from Spanish or English text/voice commands.
        Supports compound commands such as 'Modo oscuro y cambia a inglés'.
        """
        norm = _normalize_text(query)
        actions: List[UIAction] = []

        # 1. Theme switching (Light / Dark)
        dark_patterns = [
            r"\bmodo oscuro\b", r"\btema oscuro\b", r"\bfondo oscuro\b", r"\bmodo noche\b",
            r"\bactivar oscuro\b", r"\bponer oscuro\b", r"\bcambiar a oscuro\b", r"\bcambia a oscuro\b",
            r"\bdark mode\b", r"\bdark theme\b", r"\bswitch to dark\b", r"\bturn on dark\b", r"\bset dark\b",
            r"^oscuro$", r"^dark$"
        ]
        light_patterns = [
            r"\bmodo claro\b", r"\btema claro\b", r"\bfondo claro\b", r"\bmodo dia\b", r"\bmodo blanco\b",
            r"\bactivar claro\b", r"\bponer claro\b", r"\bcambiar a claro\b", r"\bcambia a claro\b",
            r"\blight mode\b", r"\blight theme\b", r"\bswitch to light\b", r"\bturn on light\b", r"\bset light\b",
            r"^claro$", r"^light$"
        ]

        if any(re.search(p, norm) for p in dark_patterns):
            actions.append(UIAction(type="SET_THEME", value="dark", label="Dark Mode / Modo Oscuro"))
        elif any(re.search(p, norm) for p in light_patterns):
            actions.append(UIAction(type="SET_THEME", value="light", label="Light Mode / Modo Claro"))

        # 2. Language switching (ES / EN)
        en_patterns = [
            r"\bcambia a ingles\b", r"\bcambiar a ingles\b", r"\bponer en ingles\b", r"\bpon en ingles\b",
            r"\bidioma ingles\b", r"\bmodo ingles\b", r"\ben ingles\b", r"\btraduce a ingles\b",
            r"\bswitch to english\b", r"\bchange to english\b", r"\bset language to english\b",
            r"\benglish mode\b", r"\bspeak english\b", r"^ingles$", r"^english$"
        ]
        es_patterns = [
            r"\bcambia a espanol\b", r"\bcambiar a espanol\b", r"\bponer en espanol\b", r"\bpon en espanol\b",
            r"\bidioma espanol\b", r"\bmodo espanol\b", r"\ben espanol\b", r"\bcastellano\b",
            r"\bswitch to spanish\b", r"\bchange to spanish\b", r"\bset language to spanish\b",
            r"\bspanish mode\b", r"\bspeak spanish\b", r"^espanol$", r"^spanish$"
        ]

        if any(re.search(p, norm) for p in en_patterns):
            actions.append(UIAction(type="SET_LANGUAGE", value="en", label="English (EN)"))
        elif any(re.search(p, norm) for p in es_patterns):
            actions.append(UIAction(type="SET_LANGUAGE", value="es", label="Español (ES)"))

        # 3. Navigation commands (only if navigation verb or short direct target)
        nav_intent = bool(re.search(
            r"\b(ir a|abre|abrir|mostrar|muestra|ver|navega|navegar|llevame|go to|open|show|navigate|view)\b",
            norm
        )) or len(norm.split()) <= 3

        if nav_intent:
            route_keywords: List[Tuple[str, str, List[str]]] = [
                ("/audit", "Audit Logs / Bitácora", ["auditoria", "bitacora", "audit", "logs"]),
                ("/employees", "Employees / Colaboradores", ["empleados", "colaboradores", "employees", "rrhh"]),
                ("/hr-events", "JML Events / Eventos JML", ["eventos jml", "eventos rrhh", "hr events", "jml events"]),
                ("/approvals", "Approvals / Aprobaciones", ["aprobaciones", "approvals"]),
                ("/playbooks", "Playbooks JML", ["playbooks", "playbook"]),
                ("/integrations", "IAM Integrations / Integraciones", ["integraciones", "integrations"]),
                ("/incidents", "Incidents / Incidencias", ["incidencias", "incidentes", "incidents"]),
                ("/reports", "Reports / Reportes", ["reportes", "informes", "evidencia", "reports"]),
                ("/ai-assistant", "AI Assistant / Asistente IA", ["asistente", "ai assistant"]),
                ("/dashboard", "Dashboard", ["dashboard", "inicio", "panel principal", "home"]),
            ]
            for route, label, keywords in route_keywords:
                if any(kw in norm for kw in keywords):
                    # Avoid hijacking analytical questions like "qué es ISO 27001 en auditoría"
                    if not re.search(r"\b(que es|como|por que|explica|what is|how does|why|explain)\b", norm):
                        actions.append(UIAction(type="NAVIGATE", value=route, label=label))
                        break

        # 4. Anomaly Scan trigger
        if re.search(r"\b(escanear anomalias|detectar anomalias|escaneo de anomalias|scan anomalies|run anomaly scan|detect anomalies)\b", norm):
            actions.append(UIAction(type="RUN_ANOMALY_SCAN", value="30", label="Anomaly Scan (30d)"))

        return actions

    @staticmethod
    def _sanitize_ui_actions(raw_actions: List[Dict[str, Any]]) -> List[UIAction]:
        """Strict allowlist validation so LLM output can NEVER trigger unauthorized actions."""
        valid: List[UIAction] = []
        seen = set()
        for item in raw_actions or []:
            if not isinstance(item, dict):
                continue
            a_type = str(item.get("type", "")).upper().strip()
            a_val = str(item.get("value", "")).strip()
            a_label = item.get("label")
            if a_type not in ALLOWED_UI_ACTION_TYPES:
                continue
            if a_type == "SET_THEME" and a_val not in ("dark", "light"):
                continue
            if a_type == "SET_LANGUAGE" and a_val not in ("es", "en"):
                continue
            if a_type == "NAVIGATE" and a_val not in ALLOWED_ROUTES:
                continue
            if a_type == "RUN_ANOMALY_SCAN":
                a_val = a_val if a_val.isdigit() else "30"
            key = (a_type, a_val)
            if key not in seen:
                seen.add(key)
                valid.append(UIAction(type=a_type, value=a_val, label=str(a_label) if a_label else None))
        return valid

    @staticmethod
    def _call_gemini_structured(
        query: str,
        target_lang: str,
        current_theme: str,
        input_mode: str,
        detected_actions: List[UIAction]
    ) -> Optional[Dict[str, Any]]:
        """
        Calls Google Gemini API (via google-genai SDK or REST fallback) to generate a structured JSON response
        with answer, spoken_summary, citations, and safe UI actions.
        """
        if not AISecurityService._has_valid_gemini_key():
            return None

        lang_name = "English" if target_lang == "en" else "Spanish"
        system_instruction = (
            "You are the bilingual Voice & Text AI Security Assistant for the JML Security Automation Platform "
            "(Joiner-Mover-Leaver, Zero Trust, RBAC differential least privilege, ISO/IEC 27001:2022 A.5.15, A.5.16, A.5.18, A.8.15).\n"
            "STRICT ZERO TRUST GUARDRAIL: You may ONLY emit safe UI/UX actions from this exact allowlist:\n"
            "- {\"type\": \"SET_THEME\", \"value\": \"dark\" | \"light\", \"label\": \"...\"}\n"
            "- {\"type\": \"SET_LANGUAGE\", \"value\": \"es\" | \"en\", \"label\": \"...\"}\n"
            "- {\"type\": \"NAVIGATE\", \"value\": \"/dashboard\"|\"/employees\"|\"/hr-events\"|\"/approvals\"|\"/playbooks\"|\"/integrations\"|\"/audit\"|\"/incidents\"|\"/reports\"|\"/ai-assistant\", \"label\": \"...\"}\n"
            "- {\"type\": \"RUN_ANOMALY_SCAN\", \"value\": \"30\", \"label\": \"...\"}\n"
            "NEVER emit IAM privilege mutations. If the user asks to change theme or language, confirm it clearly in the TARGET language.\n"
            "Return ONLY valid JSON with keys: answer (string), spoken_summary (short 1-sentence string suitable for speech synthesis), "
            "citations (list of strings), ui_actions (list of objects)."
        )
        user_prompt = (
            f"Target response language: {lang_name}\n"
            f"Current theme: {current_theme}\n"
            f"Input mode: {input_mode}\n"
            f"Pre-detected UI actions: {json.dumps([a.model_dump() for a in detected_actions], ensure_ascii=False)}\n"
            f"User message: {query}\n"
            f"Respond in {lang_name} as valid JSON."
        )

        candidate_models = AISecurityService._get_candidate_gemini_models()

        # 1. Preferred: official google-genai SDK (tries configured model + fallbacks)
        if GEMINI_SDK_AVAILABLE and genai is not None:
            client = genai.Client(api_key=settings.GEMINI_API_KEY.strip())
            for model_name in candidate_models:
                try:
                    config = genai_types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=settings.AI_TEMPERATURE,
                        response_mime_type="application/json",
                    )
                    resp = client.models.generate_content(
                        model=model_name,
                        contents=user_prompt,
                        config=config,
                    )
                    parsed = AISecurityService._parse_json_safely(resp.text or "")
                    if parsed and parsed.get("answer"):
                        AISecurityService._last_gemini_error = None
                        parsed["_model_used"] = model_name
                        return parsed
                except Exception as e:
                    AISecurityService._last_gemini_error = f"SDK({model_name}): {str(e)[:220]}"
                    logger.warning(f"Gemini SDK call failed for {model_name}: {e}")

        # 2. Secondary: Direct Gemini REST API via httpx (API key in header, never in URL logs)
        if HTTPX_AVAILABLE and httpx is not None:
            for model_name in candidate_models:
                try:
                    url = (
                        f"https://generativelanguage.googleapis.com/v1beta/models/"
                        f"{model_name}:generateContent"
                    )
                    payload = {
                        "system_instruction": {"parts": [{"text": system_instruction}]},
                        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                        "generationConfig": {
                            "temperature": settings.AI_TEMPERATURE,
                            "responseMimeType": "application/json",
                        },
                    }
                    with httpx.Client(timeout=15.0) as client:
                        r = client.post(
                            url,
                            json=payload,
                            headers={"x-goog-api-key": settings.GEMINI_API_KEY.strip()},
                        )
                        r.raise_for_status()
                        data = r.json()
                        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                        raw_text = "".join(p.get("text", "") for p in parts).strip()
                        parsed = AISecurityService._parse_json_safely(raw_text)
                        if parsed and parsed.get("answer"):
                            AISecurityService._last_gemini_error = None
                            parsed["_model_used"] = model_name
                            return parsed
                except Exception as e:
                    AISecurityService._last_gemini_error = f"REST({model_name}): {str(e)[:220]}"
                    logger.warning(f"Gemini REST fallback failed for {model_name}: {e}")

        return None

    @staticmethod
    def answer_assistant_query(
        query: str,
        context_type: str = "GENERAL",
        language: str = "es",
        input_mode: str = "text",
        current_theme: str = "dark"
    ) -> AIAssistantQueryResponse:
        """
        Bilingual Voice & Text AI Assistant powered by Google Gemini API with deterministic
        UI command execution (Light/Dark theme, ES/EN language, navigation, anomaly scan)
        and high-precision ISO 27001 / JML fallback.
        """
        det_actions = AISecurityService._extract_deterministic_ui_actions(query)

        # If the user explicitly asked to switch language, reply in the new target language immediately
        target_lang = "en" if (language or "es").lower().startswith("en") else "es"
        for act in det_actions:
            if act.type == "SET_LANGUAGE" and act.value in ("es", "en"):
                target_lang = act.value

        # 1. Try Google Gemini API (primary)
        gemini_result = AISecurityService._call_gemini_structured(
            query=query,
            target_lang=target_lang,
            current_theme=current_theme,
            input_mode=input_mode,
            detected_actions=det_actions,
        )

        if gemini_result and isinstance(gemini_result, dict) and gemini_result.get("answer"):
            model_used = gemini_result.get("_model_used") or settings.GEMINI_MODEL
            merged_raw = [a.model_dump() for a in det_actions] + list(gemini_result.get("ui_actions") or [])
            safe_actions = AISecurityService._sanitize_ui_actions(merged_raw)
            citations = gemini_result.get("citations") or [f"Google Gemini ({model_used})", "ISO/IEC 27001:2022"]
            spoken = gemini_result.get("spoken_summary") or str(gemini_result["answer"])[:180]
            return AIAssistantQueryResponse(
                query=query,
                answer=str(gemini_result["answer"]),
                citations=[str(c) for c in citations],
                confidence=0.99,
                ui_actions=safe_actions,
                provider=f"Google Gemini ({model_used})",
                spoken_summary=str(spoken),
            )

        # 2. If deterministic UI actions were detected (and Gemini wasn't available), execute cleanly in target language
        if det_actions:
            confirmations_es: List[str] = []
            confirmations_en: List[str] = []
            for act in det_actions:
                if act.type == "SET_THEME":
                    if act.value == "dark":
                        confirmations_es.append("Activando el **Modo Oscuro** en la interfaz")
                        confirmations_en.append("Switching the interface to **Dark Mode**")
                    else:
                        confirmations_es.append("Activando el **Modo Claro** en la interfaz")
                        confirmations_en.append("Switching the interface to **Light Mode**")
                elif act.type == "SET_LANGUAGE":
                    if act.value == "en":
                        confirmations_es.append("Cambiando el idioma de la plataforma a **Inglés (EN)**")
                        confirmations_en.append("Switching the platform language to **English (EN)**")
                    else:
                        confirmations_es.append("Cambiando el idioma de la plataforma a **Español (ES)**")
                        confirmations_en.append("Switching the platform language to **Spanish (ES)**")
                elif act.type == "NAVIGATE":
                    confirmations_es.append(f"Navegando al módulo **{act.label or act.value}**")
                    confirmations_en.append(f"Navigating to **{act.label or act.value}**")
                elif act.type == "RUN_ANOMALY_SCAN":
                    confirmations_es.append("Iniciando el **escaneo heurístico de anomalías IAM (30 días)**")
                    confirmations_en.append("Starting the **IAM anomaly scan (30 days)**")

            if target_lang == "en":
                ans = "Command executed: " + "; ".join(confirmations_en) + ". Action logged in the ISO 27001 audit trail."
                spoken = "Done. " + ", ".join(confirmations_en).replace("**", "") + "."
            else:
                ans = "Orden ejecutada: " + "; ".join(confirmations_es) + ". Acción registrada en la bitácora de auditoría ISO 27001."
                spoken = "Listo. " + ", ".join(confirmations_es).replace("**", "") + "."

            return AIAssistantQueryResponse(
                query=query,
                answer=ans,
                citations=["Gemini UI Command Engine", "ISO/IEC 27001:2022 A.8.15"],
                confidence=0.99,
                ui_actions=det_actions,
                provider="Gemini Command Engine (Fallback)",
                spoken_summary=spoken,
            )

        # 3. Secondary LangChain (Groq / OpenAI) if configured
        llm, mode = AISecurityService.get_llm()
        if llm is not None:
            try:
                lang_instr = "Respond in English." if target_lang == "en" else "Responde en español."
                prompt = PromptTemplate.from_template(
                    "Eres el asistente especializado de ciberseguridad e IAM de la plataforma JML Security Platform.\n"
                    "Directriz Zero Trust estricta: Solo proporcionas explicaciones analíticas, guías de playbooks y referencias a normas (ISO/IEC 27001:2022 A.5.15, A.5.16, A.5.18, A.8.15). Jamás modificas privilegios.\n"
                    "{lang_instr}\n"
                    "Pregunta del operador: {query}\n"
                    "Responde de forma técnica, precisa y estructurada:"
                )
                chain = prompt | llm
                response = chain.invoke({"query": query, "lang_instr": lang_instr})
                ans_text = response.content if hasattr(response, "content") else str(response)
                return AIAssistantQueryResponse(
                    query=query,
                    answer=ans_text,
                    citations=[f"LangChain ({mode})", "ISO/IEC 27001:2022", "JML Security Playbooks"],
                    confidence=0.98,
                    ui_actions=[],
                    provider=mode,
                    spoken_summary=ans_text[:180],
                )
            except Exception as e:
                logger.warning(f"Secondary LLM call failed, falling back to deterministic RAG: {e}")

        # 4. Deterministic High-Precision Bilingual RAG Engine
        q_norm = _normalize_text(query)
        if any(k in q_norm for k in ("iso", "27001", "control", "compliance", "auditoria", "audit")):
            if target_lang == "en":
                answer = (
                    "The JML Security Platform enforces technical controls aligned with ISO/IEC 27001:2022:\n"
                    "- A.5.15 (Access Control): Strict RBAC with Segregation of Duties (SoD) across backend and UI.\n"
                    "- A.5.16 (Identity Management): Automated Joiner–Mover–Leaver lifecycle preventing orphan accounts.\n"
                    "- A.5.18 (Access Rights): Differential set calculation (Current \\ Target) in Movers and full revocation in Leavers.\n"
                    "- A.8.15 & A.8.16 (Logging & Monitoring): Non-repudiable audit trail with UUIDv4 correlation_id."
                )
                spoken = "JML Security Platform enforces ISO 27001 controls A.5.15, A.5.16, A.5.18, and A.8.15 with full audit traceability."
            else:
                answer = (
                    "La plataforma JML Security Platform implementa controles técnicos alineados con ISO/IEC 27001:2022:\n"
                    "- A.5.15 (Control de Acceso): Aplicación de RBAC estricto en frontend y backend con segregación de funciones.\n"
                    "- A.5.16 (Gestión de Identidades): Automatización del ciclo de vida Joiner-Mover-Leaver evitando cuentas huérfanas.\n"
                    "- A.5.18 (Derechos de Acceso): Cálculo diferencial de permisos en Movers y revocación total en Leavers con evidencia verificable.\n"
                    "- A.8.15 y A.8.16 (Registro y Monitoreo): Bitácora no repudiable de eventos, voz y navegación correlacionada."
                )
                spoken = "La plataforma implementa controles ISO 27001 A.5.15, A.5.16, A.5.18 y A.8.15 con bitácora auditable."
            citations = ["ISO/IEC 27001:2022 Annex A", "Corporate Security Policy v2.1"]
        elif any(k in q_norm for k in ("mover", "cambio", "diferencial", "privilege creep", "least privilege", "minimo privilegio")):
            if target_lang == "en":
                answer = (
                    "The MOVER workflow executes a strict differential set calculation under the Principle of Least Privilege (PoLP):\n"
                    "1. Computes obsolete permissions Δ_revoke = S_current \\ S_target and revokes them immediately.\n"
                    "2. Computes new authorized entitlements Δ_grant = S_target \\ S_current.\n"
                    "3. Prevents Privilege Creep with 0% residual permissions and logs every action in the audit trail."
                )
                spoken = "The MOVER playbook computes the differential set to revoke obsolete privileges and prevent privilege creep."
            else:
                answer = (
                    "El flujo MOVER ejecuta un cálculo diferencial estricto bajo el Principio de Mínimo Privilegio (PoLP):\n"
                    "1. Calcula permisos obsoletos Δ_revoke = S_actual \\ S_objetivo y los revoca inmediatamente.\n"
                    "2. Concede nuevos accesos autorizados Δ_grant = S_objetivo \\ S_actual tras aprobación si aplica.\n"
                    "3. Erradica al 100% los privilegios residuales (Privilege Creep) y genera evidencia auditable."
                )
                spoken = "El flujo MOVER aplica cálculo diferencial de conjuntos para revocar privilegios obsoletos y evitar acumulación de permisos."
            citations = ["Playbook MOVER-01", "RBAC Entitlement Matrix"]
        elif any(k in q_norm for k in ("leaver", "baja", "offboarding", "revocar", "revoke")):
            if target_lang == "en":
                answer = (
                    "The LEAVER workflow automates secure offboarding with zero residual access:\n"
                    "1. Invalidates active sessions and revokes refresh tokens across Entra ID, Active Directory, and Google Workspace.\n"
                    "2. Suspends accounts non-destructively to preserve legal hold.\n"
                    "3. Executes active Zero Trust post-provisioning verification (verify_account_status)."
                )
                spoken = "The LEAVER workflow revokes active tokens, suspends accounts non-destructively, and runs Zero Trust verification."
            else:
                answer = (
                    "El flujo LEAVER automatiza la salida garantizando cero accesos residuales:\n"
                    "1. Invalida sesiones activas y revoca tokens de actualización en Entra ID, Active Directory y Google Workspace.\n"
                    "2. Deshabilita las cuentas sin destruirlas, preservando retención legal de buzones y archivos.\n"
                    "3. Ejecuta sondeo activo Zero Trust (verify_account_status) para confirmar el estado deshabilitado."
                )
                spoken = "El flujo LEAVER revoca tokens, deshabilita cuentas y verifica su estado con sondeo Zero Trust."
            citations = ["Playbook LEAVER-01", "Data Retention Policy"]
        elif any(k in q_norm for k in ("ayuda", "help", "comandos", "commands", "voz", "voice")):
            if target_lang == "en":
                answer = (
                    "Available voice & text commands:\n"
                    "- Theme: 'Dark mode' / 'Light mode'\n"
                    "- Language: 'Switch to Spanish' / 'Switch to English'\n"
                    "- Navigation: 'Go to Audit', 'Open Dashboard', 'Open Employees', 'Open Incidents'\n"
                    "- Security Q&A: Ask about ISO 27001, MOVER differential PoLP, LEAVER revocation, or run 'Scan anomalies'."
                )
                spoken = "You can say Dark mode, Light mode, Switch to Spanish, Go to Audit, or ask ISO 27001 security questions."
            else:
                answer = (
                    "Comandos disponibles por voz y escritura:\n"
                    "- Tema: 'Modo oscuro' / 'Modo claro'\n"
                    "- Idioma: 'Cambia a inglés' / 'Cambia a español'\n"
                    "- Navegación: 'Ir a auditoría', 'Abrir dashboard', 'Ver empleados', 'Abrir incidencias'\n"
                    "- Seguridad IAM: Pregunta sobre ISO 27001, cálculo diferencial MOVER, revocación LEAVER o di 'Escanear anomalías'."
                )
                spoken = "Puedes decir Modo oscuro, Modo claro, Cambia a inglés, Ir a auditoría o consultar sobre ISO 27001."
            citations = ["Voice & Text Assistant Guide"]
        else:
            if target_lang == "en":
                answer = (
                    f"JML Security AI Assistant (Gemini Engine): Query received — '{query}'. "
                    "Try voice or text commands such as 'Dark mode', 'Light mode', 'Switch to Spanish', 'Go to Audit', "
                    "or ask about ISO 27001 controls, MOVER differential least privilege, and LEAVER offboarding."
                )
                spoken = "Query processed. You can also ask me to switch theme, change language, or navigate modules."
            else:
                answer = (
                    f"Asistente JML Security AI (Motor Gemini): Consulta procesada — '{query}'. "
                    "Puedes usar comandos por voz o texto como 'Modo oscuro', 'Modo claro', 'Cambia a inglés', 'Ir a auditoría', "
                    "o consultar sobre controles ISO 27001, cálculo diferencial MOVER y revocación LEAVER."
                )
                spoken = "Consulta procesada. También puedes pedirme cambiar el tema, cambiar de idioma o navegar por los módulos."
            citations = ["JML Platform Operations Manual"]

        return AIAssistantQueryResponse(
            query=query,
            answer=answer,
            citations=citations,
            confidence=0.96,
            ui_actions=[],
            provider="Gemini Hybrid Fallback (Deterministic RAG)",
            spoken_summary=spoken,
        )

    @staticmethod
    def process_voice_command(
        audio_base64: str,
        mime_type: str = "audio/webm",
        language: str = "es",
        current_theme: str = "dark",
        fallback_transcript: Optional[str] = None
    ) -> AIAssistantQueryResponse:
        """
        Multimodal voice processor using Google Gemini Audio API (SDK + REST).
        Works universally across Brave, Firefox, Chrome, Edge, and Safari because
        audio is captured via standard MediaRecorder rather than browser-proprietary SpeechRecognition.
        """
        target_lang = "en" if (language or "es").lower().startswith("en") else "es"
        clean_b64 = (audio_base64 or "").strip()
        if "," in clean_b64 and clean_b64.startswith("data:"):
            clean_b64 = clean_b64.split(",", 1)[1]
        clean_mime = (mime_type or "audio/webm").split(";")[0].strip() or "audio/webm"

        audio_bytes = b""
        if clean_b64:
            try:
                audio_bytes = base64.b64decode(clean_b64)
            except Exception as e:
                logger.warning(f"Invalid base64 audio payload: {e}")

        if audio_bytes and AISecurityService._has_valid_gemini_key():
            lang_name = "English" if target_lang == "en" else "Spanish"
            system_instruction = (
                "You are the bilingual Voice AI Security Assistant for the JML Security Automation Platform.\n"
                "Listen carefully to the user's audio clip.\n"
                "1. Transcribe exactly what the user said into 'transcript'.\n"
                "2. If the user asks to change visual theme ('modo oscuro'/'dark mode' -> dark, 'modo claro'/'light mode' -> light), "
                "change language ('cambia a inglés'/'switch to english' -> en, 'cambia a español'/'switch to spanish' -> es), "
                "navigate to a module (/dashboard, /employees, /hr-events, /approvals, /playbooks, /integrations, /audit, /incidents, /reports, /ai-assistant), "
                "or scan anomalies (RUN_ANOMALY_SCAN), emit those exact safe UI actions in 'ui_actions'.\n"
                "3. STRICT ZERO TRUST GUARDRAIL: Never emit IAM privilege mutations.\n"
                "4. Respond in the TARGET language (if user asked to switch language, reply in that NEW language!).\n"
                "Return ONLY valid JSON with keys: transcript (string), answer (string), spoken_summary (short 1-sentence string), "
                "citations (list of strings), ui_actions (list of {type, value, label})."
            )
            prompt_text = (
                f"Current UI language: {lang_name}. Current theme: {current_theme}. "
                f"Transcribe the audio and respond in valid JSON."
            )

            candidate_models = AISecurityService._get_candidate_gemini_models()

            parsed: Optional[Dict[str, Any]] = None
            model_used = candidate_models[0] if candidate_models else settings.GEMINI_MODEL

            # 1. Google GenAI SDK multimodal audio
            if GEMINI_SDK_AVAILABLE and genai is not None and genai_types is not None:
                client = genai.Client(api_key=settings.GEMINI_API_KEY.strip())
                for m_name in candidate_models:
                    try:
                        audio_part = genai_types.Part.from_bytes(data=audio_bytes, mime_type=clean_mime)
                        config = genai_types.GenerateContentConfig(
                            system_instruction=system_instruction,
                            temperature=settings.AI_TEMPERATURE,
                            response_mime_type="application/json",
                        )
                        resp = client.models.generate_content(
                            model=m_name,
                            contents=[prompt_text, audio_part],
                            config=config,
                        )
                        data = AISecurityService._parse_json_safely(resp.text or "")
                        if data and (data.get("transcript") or data.get("answer")):
                            parsed = data
                            model_used = m_name
                            AISecurityService._last_gemini_error = None
                            break
                    except Exception as e:
                        AISecurityService._last_gemini_error = f"AudioSDK({m_name}): {str(e)[:220]}"
                        logger.warning(f"Gemini audio SDK failed for {m_name}: {e}")

            # 2. REST API multimodal audio fallback (API key passed securely in header)
            if parsed is None and HTTPX_AVAILABLE and httpx is not None:
                for m_name in candidate_models:
                    try:
                        url = (
                            f"https://generativelanguage.googleapis.com/v1beta/models/"
                            f"{m_name}:generateContent"
                        )
                        payload = {
                            "system_instruction": {"parts": [{"text": system_instruction}]},
                            "contents": [{
                                "role": "user",
                                "parts": [
                                    {"text": prompt_text},
                                    {"inline_data": {"mime_type": clean_mime, "data": clean_b64}},
                                ],
                            }],
                            "generationConfig": {
                                "temperature": settings.AI_TEMPERATURE,
                                "responseMimeType": "application/json",
                            },
                        }
                        with httpx.Client(timeout=25.0) as client:
                            r = client.post(
                                url,
                                json=payload,
                                headers={"x-goog-api-key": settings.GEMINI_API_KEY.strip()},
                            )
                            r.raise_for_status()
                            body = r.json()
                            parts = body.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                            raw_text = "".join(p.get("text", "") for p in parts).strip()
                            data = AISecurityService._parse_json_safely(raw_text)
                            if data and (data.get("transcript") or data.get("answer")):
                                parsed = data
                                model_used = m_name
                                AISecurityService._last_gemini_error = None
                                break
                    except Exception as e:
                        AISecurityService._last_gemini_error = f"AudioREST({m_name}): {str(e)[:220]}"
                        logger.warning(f"Gemini audio REST failed for {m_name}: {e}")

            if parsed:
                transcript = str(parsed.get("transcript") or fallback_transcript or "[Audio]").strip()
                det_actions = AISecurityService._extract_deterministic_ui_actions(transcript)
                merged_raw = [a.model_dump() for a in det_actions] + list(parsed.get("ui_actions") or [])
                safe_actions = AISecurityService._sanitize_ui_actions(merged_raw)
                answer_text = str(parsed.get("answer") or "").strip()
                if not answer_text:
                    # Fallback answer built deterministically from transcript
                    return AISecurityService.answer_assistant_query(
                        query=transcript,
                        context_type="UI_COMMAND",
                        language=target_lang,
                        input_mode="voice",
                        current_theme=current_theme,
                    )
                spoken = str(parsed.get("spoken_summary") or answer_text[:180])
                citations = parsed.get("citations") or [f"Google Gemini Audio ({model_used})", "ISO/IEC 27001:2022 A.8.15"]
                return AIAssistantQueryResponse(
                    query=transcript,
                    answer=answer_text,
                    citations=[str(c) for c in citations],
                    confidence=0.99,
                    ui_actions=safe_actions,
                    provider=f"Google Gemini Audio ({model_used})",
                    spoken_summary=spoken,
                )

        # Fallback if browser Web Speech API captured text while MediaRecorder recorded
        if fallback_transcript and fallback_transcript.strip():
            return AISecurityService.answer_assistant_query(
                query=fallback_transcript.strip(),
                context_type="UI_COMMAND",
                language=target_lang,
                input_mode="voice",
                current_theme=current_theme,
            )

        if target_lang == "en":
            msg = (
                "I received your audio recording, but Google Gemini could not transcribe it right now. "
                "Verify that GEMINI_API_KEY is valid in Render and speak clearly for 1–3 seconds before clicking Stop."
            )
        else:
            msg = (
                "Recibí tu grabación de audio, pero Google Gemini no pudo transcribirla en este momento. "
                "Verifica que tu GEMINI_API_KEY sea válida en Render y habla claramente durante 1 a 3 segundos antes de pulsar Detener."
            )
        return AIAssistantQueryResponse(
            query="[Audio]",
            answer=msg,
            citations=["Gemini Audio Engine"],
            confidence=0.5,
            ui_actions=[],
            provider="Gemini Audio (Fallback)",
            spoken_summary=msg,
        )
