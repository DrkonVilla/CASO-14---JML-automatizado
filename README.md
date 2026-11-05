# JML Security Automation Platform — CASO 14

Plataforma Web Empresarial de Ciberseguridad para la **Automatización y Auditoría del Ciclo de Vida de Identidades y Accesos (Joiner–Mover–Leaver)**, alineada con los controles de **ISO/IEC 27001:2022 (A.5.15, A.5.16, A.5.18, A.8.15, A.8.16)**, principios de **Zero Trust**, **Separación de Funciones (SoD)** y **Mínimo Privilegio**.

---

## 1. Características Principales de la Solución

- **Ciclo JML Completo y Automatizado:**
  - **Joiner (Alta):** Aprovisionamiento simultáneo en Microsoft Entra ID (Azure AD), Active Directory On-Premises (LDAPS) y Google Workspace. Control de fecha efectiva para prevenir habilitaciones prematuras.
  - **Mover (Cambio de Rol):** Algoritmo de cálculo diferencial de privilegios. Retiro obligatorio de grupos anteriores antes de asignar nuevos roles, previniendo la acumulación injustificada (*Privilege Creep*).
  - **Leaver (Baja):** Revocación inmediata de sesiones activas y tokens OAuth/OIDC. Deshabilitación no destructiva de cuentas con preservación legal de buzones y archivos.
- **Gobernanza y Separación de Funciones (SoD):**
  - Matriz RBAC con 7 roles especializados (`SUPERADMIN`, `IAM_ADMIN`, `IT_OPERATOR`, `HR_ANALYST`, `APPROVER`, `AUDITOR`, `READONLY`).
  - Bloqueo algorítmico estricto de auto-aprobación (`requester_id != approver_id`).
- **Orquestación Desacoplada con n8n:**
  - 6 flujos de automatización funcionales listos para importar (Webhooks, Switch, Backoff exponencial de reintentos, escaneo de reconciliación y alertas multicanal).
- **Escáner de Reconciliación IAM:**
  - Detección proactiva de cuentas huérfanas, cuentas zombi y privilegios residuales con generación automática de incidentes de seguridad.
- **Bitácora Inmutable y Trazabilidad Extrema:**
  - Registro de auditoría criptográfico en PostgreSQL correlacionando cada acción con `user_id`, `session_id` y `correlation_id` extremo a extremo.
- **Generación de Reportes Oficiales Multiformato:**
  - Exportación real de informes ejecutivos y de cumplimiento ISO/IEC 27001 en formato **PDF** (ReportLab), **Word** (`python-docx`) y **Excel** (`openpyxl`).
- **Asistente de IA con Guardrails Inquebrantables:**
  - Análisis explicativo de incidencias y correlación de eventos con LangChain. **Prohibición estricta de ejecución autónoma sobre permisos o cuentas**.

---

## 2. Estructura del Repositorio

```text
├── backend/                  # API REST FastAPI + SQLAlchemy 2.0 + Pydantic v2
│   ├── app/
│   │   ├── api/v1/           # Endpoints versionados (Auth, Users, JML, Incidents, Reports...)
│   │   ├── integrations/     # Adaptadores IAM (Entra ID, AD LDAPS, Google Workspace, Mock)
│   │   ├── models/           # Entidades relacionales SQLAlchemy (Base, Auth, HR, Governance)
│   │   ├── schemas/          # Esquemas Pydantic con validación tipada
│   │   ├── services/         # Motores de negocio (JML Engine, SoD, Reconciliación, Reportes)
│   │   ├── utils/            # Seguridad JWT/Bcrypt, Logger JSON estructurado, Seed Data
│   │   ├── config.py         # Configuración y variables de entorno Pydantic Settings
│   │   ├── database.py       # Conexión transaccional PostgreSQL / SQLite
│   │   └── main.py           # Aplicación ASGI FastAPI y middlewares
│   ├── test_suite_fast.py    # Suite de pruebas automatizadas end-to-end (12/12 tests OK)
│   ├── requirements.txt      # Dependencias backend fijadas
│   └── Dockerfile            # Imagen Docker optimizada (Python 3.12-slim)
├── frontend/                 # Portal Web React 18 + TypeScript + Vite + Tailwind CSS
│   ├── src/
│   │   ├── components/       # Componentes visuales accesibles (Sidebar, Header, Layout)
│   │   ├── contexts/         # Contexto global de autenticación y RBAC (AuthContext)
│   │   ├── pages/            # Vistas operativas (Dashboard, Employees, JML, Approvals...)
│   │   ├── services/         # Cliente API con inyección de headers de correlación
│   │   └── types/            # Tipos e interfaces TypeScript exhaustivas
│   ├── package.json          # Dependencias frontend
│   ├── vite.config.ts        # Configuración de empaquetado Vite
│   ├── tailwind.config.js    # Diseño corporativo y paleta de seguridad
│   ├── nginx.conf            # Configuración para proxy inverso Nginx en contenedor
│   └── Dockerfile            # Multi-stage build (Node 20 -> Nginx Alpine)
├── n8n/                      # Motor de Automatización & Playbooks
│   ├── workflows/            # 6 flujos JSON funcionales e importables
│   │   ├── 01_joiner_workflow.json
│   │   ├── 02_mover_workflow.json
│   │   ├── 03_leaver_workflow.json
│   │   ├── 04_error_retry_workflow.json
│   │   ├── 05_reconciliation_workflow.json
│   │   └── 06_alerts_notification_workflow.json
│   └── README.md             # Guía de importación, credenciales y variables de n8n
├── docs/                     # Documentación de Ingeniería y Arquitectura
│   ├── ARCHITECTURE.md       # Diagramas C4 y secuencias Mermaid de procesos JML
│   ├── DATA_MODEL.md         # Diagrama Entidad-Relación y diccionario de datos
│   ├── ISO27001_MAPPING.md   # Mapeo a controles ISO/IEC 27001:2022 y evidencias
│   ├── RBAC_MATRIX.md        # Matriz granular de roles, módulos y permisos
│   ├── TRACEABILITY_MATRIX.md# Mapeo de requisitos de Caso 14 a endpoints y vistas
│   ├── USER_MANUAL.md        # Manual operativo para RR. HH., TI y Aprobadores
│   ├── ADMIN_MANUAL.md       # Manual de administración e ingeniería IAM
│   └── INTEGRATION_GUIDE.md  # Conexión técnica paso a paso con Entra ID, AD y GW
├── docker-compose.yml        # Despliegue orquestado multi-contenedor
└── .env.example              # Plantilla de variables de entorno segura
```

---

## 3. Despliegue Rápido con Docker Compose

Para levantar toda la plataforma (Base de datos PostgreSQL, Backend FastAPI, Frontend React compilado y motor n8n) en un solo paso:

```bash
# 1. Clonar el repositorio y copiar el archivo de variables de entorno
cp .env.example .env

# 2. Iniciar todos los contenedores en segundo plano
docker compose up -d --build
```

### Puertos y Servicios Disponibles
- **Frontend Portal Web:** `http://localhost:3001` (o configurable en `.env` mediante `FRONTEND_PORT`)
- **Backend API REST & Swagger UI:** `http://localhost:8000/docs`
- **Motor de Flujos n8n:** `http://localhost:5678`
- **Base de Datos PostgreSQL (Host):** `localhost:5433` (puerto 5432 reservado internamente en red Docker)

### Credenciales de Demostración Iniciales (Pre-cargadas)
- **Superadministrador:** `admin` / `Admin12345!`
- **Administrador IAM:** `iam.admin` / `Admin12345!`
- **Operador TI:** `it.operator` / `Admin12345!`
- **Analista RR. HH.:** `hr.analyst` / `Admin12345!`
- **Aprobador:** `approver` / `Admin12345!`
- **Auditor de Seguridad:** `auditor` / `Admin12345!`

---

## 4. Ejecución de Pruebas Automatizadas

La plataforma cuenta con una suite integral de pruebas automatizadas que verifican la totalidad de las reglas de negocio, integridad de datos, RBAC y flujos de integración:

```bash
cd backend
python test_suite_fast.py
```

### Resultados de la Verificación Técnica:
```text
============================================================
JML SECURITY PLATFORM - VERIFICACIÓN DE SUITE COMPLETA (FAST)
============================================================
Base de datos inicializada: SQLite local en memoria
[PASS] test_login_success
[PASS] test_login_invalid_password
[PASS] test_users_list_authenticated
[PASS] test_jml_joiner_provisioning
[PASS] test_jml_idempotency
[PASS] test_jml_mover_differential_revocation
[PASS] test_jml_leaver_token_revocation_and_suspension
[PASS] test_approval_flow_and_sod_prevention
[PASS] test_reconciliation_orphan_detection
[PASS] test_audit_navigation_and_correlation
[PASS] test_report_generation_all_formats
[PASS] test_ai_security_guardrails
============================================================
RESUMEN: 12 PASARON, 0 FALLARON (100% EXITO)
TODOS LOS MODULOS JML, RBAC, IAM Y REPORTES VERIFICADOS OK.
============================================================
```

---

## 5. Compilación del Frontend (TypeScript & Vite)

El frontend está desarrollado con TypeScript estricto. Su empaquetado para producción se realiza mediante:

```bash
cd frontend
npm run build
```
Resultado: Compilación exitosa en `frontend/dist/` sin errores de tipado (`0 errors`).

