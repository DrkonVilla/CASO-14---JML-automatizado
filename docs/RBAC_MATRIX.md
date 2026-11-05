# Matriz de Control de Acceso Basado en Roles (RBAC) — JML Security Automation Platform

## 1. Definición de Roles del Sistema

| Rol | Código | Propósito y Alcance |
| :--- | :--- | :--- |
| **Superadministrador** | `SUPERADMIN` | Control total del sistema, configuración global, gestión de parámetros de infraestructura y claves maestras. |
| **Administrador IAM** | `IAM_ADMIN` | Gestión de conectores de identidad (Entra ID, AD, Google Workspace), políticas de aprovisionamiento, playbooks y resolución de incidencias técnicas. |
| **Operador de TI** | `IT_OPERATOR` | Ejecución y seguimiento de operaciones de aprovisionamiento, reintentos de fallos operativos y soporte de primer nivel. |
| **Analista de RR. HH.** | `HR_ANALYST` | Registro y carga masiva de colaboradores, declaración de eventos de alta (Joiner), cambios de rol (Mover) y bajas (Leaver). |
| **Aprobador** | `APPROVER` | Autorización formal de solicitudes de aprovisionamiento con privilegios elevados y cambios de cargo sensibles bajo principio SoD. |
| **Auditor de Seguridad** | `AUDITOR` | Inspección de bitácoras de auditoría, verificación de cumplimiento ISO/IEC 27001, generación de reportes oficiales (PDF, DOCX, XLSX). Solo lectura de configuraciones. |
| **Solo Consulta** | `READONLY` | Visualización restringida de indicadores agregados y tableros de control sin capacidad de modificación. |

---

## 2. Matriz Granular de Permisos por Módulo y Acción

**Convención:**
- `C` (Create): Capacidad de crear nuevos registros o solicitar acciones.
- `R` (Read): Capacidad de consultar y visualizar la información.
- `U` (Update): Capacidad de modificar registros existentes.
- `D` (Delete): Capacidad de eliminar o archivar información.
- `E` (Execute): Capacidad de disparar ejecuciones, playbooks o reintentos en proveedores IAM.
- `-` : Sin acceso permitido.

| Módulo / Funcionalidad | SUPERADMIN | IAM_ADMIN | IT_OPERATOR | HR_ANALYST | APPROVER | AUDITOR | READONLY |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Dashboard Ejecutivo & KPIs** | R | R | R | R | R | R | R |
| **Gestión de Usuarios Plataforma** | C R U D | C R U | R | - | - | R | - |
| **Gestión de Colaboradores (RR. HH.)**| C R U D | R U | R | C R U | R | R | R |
| **Eventos JML (Joiner/Mover/Leaver)** | C R U D E | C R U E | R E | C R | R | R | R |
| **Aprobaciones & Gobernanza (SoD)** | C R U E | C R U E | R | C R (Req) | R U E | R | - |
| **Motor de Aprovisionamiento IAM** | C R U D E | C R U E | R E | - | - | R | - |
| **Sistemas Conectados (Entra/AD/GW)**| C R U D E | C R U E | R | - | - | R | - |
| **Playbooks de Automatización n8n** | C R U D E | C R U E | R E | - | - | R | - |
| **Bitácora Criptográfica de Auditoría**| R | R | R | - | - | R (Export)| - |
| **Escáner de Reconciliación IAM** | C R E | C R E | R E | - | - | R | - |
| **Gestión de Incidentes de Seguridad**| C R U D | C R U | C R U | - | - | R | - |
| **Generación de Reportes Oficiales** | C R (Exp)| C R (Exp)| R (Exp)| R (Exp) | R (Exp) | C R (Exp)| - |
| **Asistente de IA (Análisis/RAG)** | R E | R E | R E | - | R E | R E | - |

---

## 3. Principio de Separación de Funciones (Segregation of Duties)

1. **Aislamiento Solicitante vs Aprobador:**
   - Un usuario con rol `HR_ANALYST` puede solicitar una excepción de acceso o un evento JML sensible, pero no tiene privilegios para resolverla (`APPROVER` requerido).
   - Si un usuario posee simultáneamente privilegios administrativos, la API bloquea de forma forzosa que `approval_requests.approver_id == approval_requests.requester_id`.
2. **Aislamiento de Operador vs Auditor:**
   - El rol `AUDITOR` carece de permisos de mutación (`Create`, `Update`, `Delete`, `Execute`) en las tablas operativas (`provisioning_operations`, `hr_events`), garantizando la independencia objetiva del registro de evidencias.
3. **Guardrails de Inteligencia Artificial:**
   - El módulo de IA tiene permiso de lectura (`R`) y ejecución analítica (`E`), pero carece de permisos de escritura directa en las tablas de credenciales o de llamada directa a las funciones de aprovisionamiento de los adaptadores IAM.

