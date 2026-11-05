# Matriz de Trazabilidad de Requisitos — CASO 14 JML

Esta matriz mapea cada requisito funcional y no funcional estipulado para el **CASO 14: Onboarding/Offboarding automatizado (Joiner–Mover–Leaver)** contra los componentes de código implementados en el backend (FastAPI), frontend (React), flujos de orquestación (n8n) y modelo relacional (PostgreSQL).

---

## 1. Mapeo de Requisitos Funcionales

| Req # | Módulo / Requisito del Caso 14 | Endpoint API Backend (FastAPI) | Componente Frontend (React) | Flujo n8n / Adaptador IAM | Tabla PostgreSQL |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **M1** | **Autenticación, Roles y Perfiles**<br/>• Login seguro con JWT/Bcrypt<br/>• Gestión de usuarios y perfiles<br/>• Sesiones activas y revocación<br/>• Control RBAC y SoD | `POST /api/v1/auth/login`<br/>`GET /api/v1/auth/me`<br/>`GET /api/v1/users/`<br/>`POST /api/v1/users/`<br/>`POST /api/v1/auth/sessions/{id}/revoke` | `Login.tsx`<br/>`AuthContext.tsx`<br/>`Header.tsx`<br/>`Sidebar.tsx` | - | `users`<br/>`user_sessions` |
| **M2** | **Dashboard Ejecutivo y Operativo**<br/>• KPIs de colaboradores y cuentas<br/>• Métricas de altas, cambios y bajas<br/>• Tiempos medios y SLAs<br/>• Filtros dinámicos por rango y área | `GET /api/v1/dashboard/metrics`<br/>`GET /api/v1/dashboard/trends` | `Dashboard.tsx`<br/>(Gráficos SVG / Tarjetas de métricas dinámicas) | - | Consultas agregadas sobre `employees`, `hr_events`, `provisioning_operations` |
| **M3** | **Gestión de Colaboradores y Eventos**<br/>• Padrón de colaboradores<br/>• Ingesta y consulta de eventos JML<br/>• Detección de duplicados<br/>• Control de fechas efectivas | `GET /api/v1/employees/`<br/>`POST /api/v1/employees/`<br/>`GET /api/v1/hr-events/`<br/>`POST /api/v1/hr-events/` | `Employees.tsx`<br/>`HREvents.tsx` | `01_joiner_workflow.json`<br/>`02_mover_workflow.json`<br/>`03_leaver_workflow.json` | `employees`<br/>`hr_events` |
| **M4** | **Onboarding Automatizado (JOINER)**<br/>• Creación de cuentas en Entra ID / AD / GW<br/>• Asignación de grupos base y licencias<br/>• Control de activación prematura<br/>• Notificaciones operativas | `POST /api/v1/hr-events/{id}/execute`<br/>`POST /api/v1/provisioning/users` | `HREvents.tsx`<br/>`Playbooks.tsx` | `01_joiner_workflow.json`<br/>`ms_graph_adapter.py`<br/>`active_directory_adapter.py`<br/>`google_workspace_adapter.py` | `provisioning_operations`<br/>`module_access_log` |
| **M5** | **Cambio de Rol (MOVER)**<br/>• Cálculo diferencial de privilegios<br/>• Retiro forzoso de accesos obsoletos<br/>• Asignación de nuevos roles<br/>• Prevención de acumulación (Creep) | `POST /api/v1/hr-events/{id}/execute`<br/>`POST /api/v1/provisioning/mover-diff` | `HREvents.tsx`<br/>`Playbooks.tsx` | `02_mover_workflow.json`<br/>`jml_engine.py` (función `_execute_mover`) | `provisioning_operations`<br/>`hr_events` (campo `execution_log`) |
| **M6** | **Offboarding Automatizado (LEAVER)**<br/>• Revocación inmediata de tokens OIDC<br/>• Suspensión no destructiva de cuenta<br/>• Retención legal de buzones y archivos<br/>• Verificación de baja efectiva | `POST /api/v1/hr-events/{id}/execute`<br/>`POST /api/v1/provisioning/leaver-offboard` | `HREvents.tsx`<br/>`Playbooks.tsx` | `03_leaver_workflow.json`<br/>`jml_engine.py` (función `_execute_leaver`) | `employees`<br/>`provisioning_operations` |
| **M7** | **Aprobaciones y Flujos de Excepción**<br/>• Aprobación previa de accesos sensibles<br/>• Bloqueo de auto-aprobación (SoD)<br/>• Justificación obligatoria y auditoría | `GET /api/v1/approvals/`<br/>`POST /api/v1/approvals/{id}/approve`<br/>`POST /api/v1/approvals/{id}/reject` | `Approvals.tsx` | - | `approval_requests` |
| **M8** | **Adaptadores de Identidad (IAM)**<br/>• Microsoft Entra ID / M365 (Graph API)<br/>• Active Directory (LDAPS)<br/>• Google Workspace (Admin SDK)<br/>• Modo Simulador Stateful | `GET /api/v1/integrations/systems`<br/>`POST /api/v1/integrations/test-connection` | `Integrations.tsx` | `ms_graph_adapter.py`<br/>`active_directory_adapter.py`<br/>`google_workspace_adapter.py`<br/>`mock_adapter.py` | - |
| **M9** | **Automatización y Playbooks (n8n)**<br/>• Orquestación desacoplada<br/>• Reintentos con backoff exponencial<br/>• Notificaciones multicanal | `GET /api/v1/playbooks/` | `Playbooks.tsx` | `n8n/workflows/`<br/>(6 flujos JSON funcionales) | - |
| **M10**| **Bitácora y Trazabilidad Extrema**<br/>• Registro de cada clic y petición<br/>• Correlación de sesión y evento<br/>• Búsqueda y filtrado de auditoría | `GET /api/v1/audit/logs`<br/>`POST /api/v1/audit/track-navigation` | `AuditLogs.tsx`<br/>`NavigationTracker.tsx` | - | `module_access_log` |
| **M11**| **Reconciliación y Cuentas Huérfanas**<br/>• Detección de cuentas sin colaborador<br/>• Detección de cuentas zombi activas<br/>• Registro de incidentes de seguridad | `POST /api/v1/provisioning/reconciliation/scan`<br/>`GET /api/v1/incidents/`<br/>`POST /api/v1/incidents/` | `Incidents.tsx` | `05_reconciliation_workflow.json`<br/>`reconciliation_service.py` | `security_incidents` |
| **M12**| **Reportes Oficiales de Cumplimiento**<br/>• Descarga de reportes ejecutivos e ISO<br/>• Formatos reales: PDF, DOCX, XLSX | `GET /api/v1/reports/download` | `Reports.tsx` | `report_generator.py`<br/>(ReportLab, python-docx, openpyxl) | - |
| **M13**| **Asistente de IA con Guardrails**<br/>• Explicación contextual de anomalías<br/>• Recomendaciones según ISO 27001<br/>• Prohibición estricta de ejecución autónoma | `POST /api/v1/ai/analyze-event`<br/>`POST /api/v1/ai/chat` | `AIAssistant.tsx` | `ai_service.py` | - |

---

## 2. Verificación de Cumplimiento de Pruebas Automatizadas

Todas las funcionalidades críticas de negocio descritas en esta matriz cuentan con pruebas unitarias y de integración end-to-end implementadas en `backend/test_suite_fast.py`, habiendo alcanzado **100% de éxito (12 de 12 casos probados y validados)** en el entorno de ejecución:

1. `test_login_success`: Validación de emisión de JWT y registro de sesión.
2. `test_login_invalid_password`: Rechazo de credenciales incorrectas (401).
3. `test_users_list_authenticated`: Verificación de protección RBAC.
4. `test_jml_joiner_provisioning`: Alta simultánea en Microsoft Entra ID, Active Directory y Google Workspace.
5. `test_jml_idempotency`: Prevención de ejecuciones duplicadas sobre el mismo evento.
6. `test_jml_mover_differential_revocation`: Retiro de privilegios antiguos antes de asignar nuevos.
7. `test_jml_leaver_token_revocation_and_suspension`: Invalidación inmediata de tokens OIDC y preservación legal.
8. `test_approval_flow_and_sod_prevention`: Bloqueo algorítmico de auto-aprobaciones.
9. `test_reconciliation_orphan_detection`: Detección de cuentas huérfanas y zombis.
10. `test_audit_navigation_and_correlation`: Trazabilidad extremo a extremo con Correlation ID.
11. `test_report_generation_all_formats`: Generación y descarga binaria de PDF, Word (.docx) y Excel (.xlsx).
12. `test_ai_security_guardrails`: Verificación de que la IA no puede invocar mutaciones operativas.

