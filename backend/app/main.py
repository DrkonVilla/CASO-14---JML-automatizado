from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.config import settings
import app.models
from app.database import engine, Base, SessionLocal
from app.api.v1 import api_router
from app.utils.logger import logger
from app.utils.seed_data import seed_database
import time

def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    except Exception as e:
        logger.error(f"Error seeding database: {str(e)}")
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("JML Security Automation Platform iniciando...")
    try:
        init_db()
        logger.info("Base de datos y datos de prueba verificados.")
    except Exception as e:
        logger.warning(f"No se pudo inicializar la base de datos automáticamente: {e}")
    yield
    logger.info("JML Security Automation Platform detenido.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
    description=(
        "Plataforma empresarial de ciberseguridad para automatizar y auditar "
        "el ciclo de vida de identidades y accesos (Joiner – Mover – Leaver), "
        "alineada con controles ISO/IEC 27001:2022 A.5.15, A.5.16 y A.5.18."
    ),
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration (allows localhost, configured FRONTEND_URL/CORS_ORIGINS, and any Vercel deployment)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_origin_regex=r"^https://.*\.vercel\.app$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Correlation ID handling in router

# Include API Router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/health", tags=["Health Checks"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "mode": "Simulated IAM" if settings.USE_MOCK_IAM else "Live Connectors"
    }

@app.get("/ready", tags=["Health Checks"])
def ready_check():
    # Verify DB connectivity
    try:
        with engine.connect() as conn:
            return {
                "status": "ready",
                "database": "connected",
                "dialect": engine.dialect.name
            }
    except Exception as e:
        return JSONResponse(status_code=503, content={"status": "not_ready", "error": str(e)})

@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Bienvenido a la API de JML Security Automation Platform",
        "docs_url": "/docs",
        "health_check": "/health"
    }

