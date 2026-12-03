import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "JML Security Automation Platform"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Security & Tokens
    SECRET_KEY: str = os.getenv("SECRET_KEY", "jml-super-secure-production-secret-key-change-in-prod-2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8  # 8 hours
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./jml_platform.db")
    
    # CORS (combines local dev origins with CORS_ORIGINS / FRONTEND_URL env vars for cloud hosting)
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "")
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "")
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]
    
    # n8n Integration
    N8N_BASE_URL: str = os.getenv("N8N_BASE_URL", "http://n8n:5678")
    N8N_WEBHOOK_URL: str = os.getenv("N8N_WEBHOOK_URL", "http://n8n:5678/webhook/jml-joiner")
    N8N_API_KEY: str = os.getenv("N8N_API_KEY", "generate_a_long_random_string_for_webhook_signature")
    JML_WEBHOOK_SECRET: str = os.getenv("JML_WEBHOOK_SECRET", "generate_a_long_random_string_for_webhook_signature")
    
    # AI / LLM Configuration (Google Gemini API primary, Groq & OpenAI secondary)
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "gemini")
    AI_MODEL: str = os.getenv("AI_MODEL", os.getenv("LLM_MODEL", "gemini-3.5-flash-lite"))
    AI_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.2"))
    
    # Simulated vs Real IAM
    USE_MOCK_IAM: bool = (os.getenv("USE_MOCK_IAM", "").lower() in ("true", "1", "yes")) or (os.getenv("IAM_SIMULATOR_MODE", "true").lower() in ("true", "1", "yes"))
    
    # Corporate Identity Integrations (when real mode is enabled)
    MS_GRAPH_TENANT_ID: str = os.getenv("MS_GRAPH_TENANT_ID", "")
    MS_GRAPH_CLIENT_ID: str = os.getenv("MS_GRAPH_CLIENT_ID", "")
    MS_GRAPH_CLIENT_SECRET: str = os.getenv("MS_GRAPH_CLIENT_SECRET", "")
    
    GOOGLE_WORKSPACE_ADMIN_EMAIL: str = os.getenv("GOOGLE_WORKSPACE_ADMIN_EMAIL", "")
    GOOGLE_SERVICE_ACCOUNT_KEY_PATH: str = os.getenv("GOOGLE_SERVICE_ACCOUNT_KEY_PATH", "")
    
    LDAP_SERVER_URL: str = os.getenv("LDAP_SERVER_URL", "ldaps://ad.corp.local:636")
    LDAP_BIND_DN: str = os.getenv("LDAP_BIND_DN", "")
    LDAP_BIND_PASSWORD: str = os.getenv("LDAP_BIND_PASSWORD", "")
    LDAP_BASE_DN: str = os.getenv("LDAP_BASE_DN", "DC=corp,DC=local")

    class Config:
        case_sensitive = True
        env_file = ".env"
        extra = "ignore"

settings = Settings()

# Merge dynamic CORS origins from environment variables (Vercel / Render / custom domains)
_extra_origins = []
if settings.CORS_ORIGINS:
    _extra_origins.extend([o.strip().rstrip("/") for o in settings.CORS_ORIGINS.split(",") if o.strip()])
if settings.FRONTEND_URL:
    _extra_origins.append(settings.FRONTEND_URL.strip().rstrip("/"))
for _origin in _extra_origins:
    if _origin and _origin not in settings.BACKEND_CORS_ORIGINS:
        settings.BACKEND_CORS_ORIGINS.append(_origin)

