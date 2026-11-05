# Mapeo y Evidencias de Controles ISO/IEC 27001:2022 — JML Security Automation Platform

## 1. Declaración de Aplicabilidad Técnica (SoA)

La plataforma **JML Security Automation Platform** implementa salvaguardas técnicas, lógicas y operativas orientadas al cumplimiento de la norma internacional **ISO/IEC 27001:2022 (Anexo A)**. 

> **Aviso de Cumplimiento:** Esta plataforma proporciona las capacidades técnicas de automatización, trazabilidad, registro de evidencias y gobierno de accesos que permiten sustentar auditorías de certificación; no obstante, la certificación ISO/IEC 27001:2022 es un proceso formal de evaluación de todo el Sistema de Gestión de Seguridad de la Información (SGSI) de la organización ante un organismo acreditado.

---

## 2. Matriz de Controles ISO/IEC 27001:2022

| Control ISO 27001:2022 | Nombre del Control | Requisito Normativo | Implementación Técnica en JML Platform | Evidencia Generada en Sistema |
| :--- | :--- | :--- | :--- | :--- |
| **A.5.15** | Control de acceso | Deben definirse y aplicarse reglas de control de acceso lógico a los sistemas de información según requisitos de negocio y seguridad. | Matriz RBAC centralizada con 7 perfiles (Superadmin, IAM Admin, Operador TI, Analista RR. HH., Aprobador, Auditor, Solo Consulta). Restricción estricta de rutas en API (FastAPI) e interfaz React. | Registro de permisos denegados en `module_access_log`. Tabla `users.role`. |
| **A.5.16** | Gestión de identidades | El ciclo de vida completo de las identidades (asignación, modificación, revocación) debe ser gestionado y controlado. | Automatización integral de los flujos **Joiner** (alta con fecha efectiva), **Mover** (cálculo de deltas y retiro previo) y **Leaver** (suspensión inmediata y revocación de tokens) a través de adaptadores para Entra ID, AD y Google Workspace. | Registros transaccionales en `hr_events` y operaciones atómicas en `provisioning_operations`. Trazabilidad mediante `correlation_id`. |
| **A.5.17** | Información sobre autenticación | La asignación y gestión de secretos de autenticación debe controlarse mediante un proceso formal. | Generación de credenciales iniciales con alta entropía criptográfica (16 caracteres, mayúsculas, minúsculas, dígitos y símbolos). Forzado de cambio de clave en primer inicio y hash Bcrypt en almacenamiento local. | Atributo `forceChangePasswordNextSignIn: true` en Microsoft Graph y marcas de tiempo de rotación en base de datos. |
| **A.5.18** | Derechos de acceso | Los derechos de acceso a información e instalaciones deben asignarse, modificarse o revocarse conforme a la política de control de acceso. | Algoritmo diferencial de privilegios en el motor Mover: al producirse un cambio de área, se retiran de manera obligatoria los grupos y licencias del puesto saliente antes de asignar los nuevos, impidiendo la acumulación injustificada de privilegios (*Privilege Creep*). | Auditoría de diferencias *Before vs After* almacenada en el campo `execution_log` de `hr_events`. |
| **A.8.15** | Registro de eventos | Deben generarse, conservarse y revisarse regularmente registros de actividad de usuarios, excepciones y eventos de seguridad. | Bitácora inmutable en la tabla `module_access_log` y trazador de navegación en el frontend. Cada petición HTTP y acción de interfaz registra `user_id`, `session_id`, `correlation_id`, `module_name`, `action`, `ip_address` y marca temporal UTC. | Reportes exportables en formato PDF, Word (DOCX) y Excel (XLSX) con sumas de verificación y firmas de autoría. |
| **A.8.16** | Actividades de monitorización | Los sistemas deben monitorizarse para detectar anomalías y comportamientos no autorizados. | Escáner heurístico de reconciliación que detecta discrepancias entre RR. HH. y los proveedores de identidad (cuentas huérfanas, cuentas zombi y privilegios residuales). Asistente de IA con guardrails para explicación de anomalías. | Tabla `security_incidents`, métricas en tiempo real en el Dashboard Ejecutivo y alertas automáticas vía webhook a canales de seguridad. |

---

## 3. Evidencias Verificables para Auditorías Externas

### 3.1 Trazabilidad Extremo a Extremo (Correlation ID)
Cada evento originado en Recursos Humanos recibe un identificador criptográfico único de correlación (ej. `CORR-JOINER-20261103-9A8B`). Dicho correlativo es propagado secuencialmente a través de:
1. El webhook o solicitud REST en FastAPI.
2. Los playbooks y nodos de automatización en n8n.
3. Las llamadas a las APIs de Microsoft Graph, LDAP y Google Workspace.
4. Las filas en `provisioning_operations`.
5. Los registros de acceso en `module_access_log`.

### 3.2 Separación de Funciones (Segregation of Duties - SoD)
La plataforma impone un control estricto a nivel de base de datos y lógica de servicio: **el colaborador que solicita o registra un evento JML queda inhabilitado para aprobar dicho evento**. Toda solicitud en `approval_requests` exige que `approver_id != requester_id`, lo cual satisface los requisitos de auditoría de control interno y prevención de fraude.

### 3.3 Preservación Legal y No Destructividad (Leaver Offboarding)
Al ejecutarse una baja:
- **Revocación Inmediata:** Los tokens de refresco y sesiones activas en Azure AD / Google Workspace son revocados inmediatamente (tiempo medio < 3 segundos).
- **Suspensión Segura:** La cuenta es deshabilitada, pero los buzones de correo Exchange, carpetas OneDrive y Drive corporativo se mantienen en estado suspendido para cumplir con los periodos de retención legal y auditoría forense, impidiendo la pérdida involuntaria de evidencia.

