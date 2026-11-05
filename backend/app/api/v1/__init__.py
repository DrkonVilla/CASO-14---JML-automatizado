from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.users import router as users_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.employees import router as employees_router
from app.api.v1.hr_events import router as hr_events_router
from app.api.v1.provisioning import router as provisioning_router
from app.api.v1.approvals import router as approvals_router
from app.api.v1.playbooks import router as playbooks_router
from app.api.v1.audit import router as audit_router
from app.api.v1.incidents import router as incidents_router
from app.api.v1.reports import router as reports_router
from app.api.v1.integrations import router as integrations_router
from app.api.v1.ai import router as ai_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Autenticación y Sesiones"])
api_router.include_router(users_router, prefix="/users", tags=["Usuarios y Roles"])
api_router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard Ejecutivo y Operativo"])
api_router.include_router(employees_router, prefix="/employees", tags=["Colaboradores RRHH"])
api_router.include_router(hr_events_router, prefix="/hr-events", tags=["Eventos RRHH (JML)"])
api_router.include_router(provisioning_router, prefix="/provisioning", tags=["Aprovisionamiento e Identidad"])
api_router.include_router(approvals_router, prefix="/approvals", tags=["Gestión de Aprobaciones"])
api_router.include_router(playbooks_router, prefix="/playbooks", tags=["Playbooks JML"])
api_router.include_router(audit_router, prefix="/audit", tags=["Auditoría y Bitácora"])
api_router.include_router(incidents_router, prefix="/incidents", tags=["Gestión de Incidencias"])
api_router.include_router(reports_router, prefix="/reports", tags=["Reportes Operacionales"])
api_router.include_router(integrations_router, prefix="/integrations", tags=["Integraciones IAM"])
api_router.include_router(ai_router, prefix="/ai", tags=["Inteligencia Artificial y Ciberseguridad"])

