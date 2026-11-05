# Modelo de Datos y Diccionario de Entidades — JML Security Automation Platform

## 1. Diagrama Entidad-Relación (ER)

```mermaid
erDiagram
    USERS ||--o{ USER_SESSIONS : "inicia"
    USERS ||--o{ APPROVAL_REQUESTS : "solicita/aprueba"
    USERS ||--o{ MODULE_ACCESS_LOG : "genera auditoria"
    EMPLOYEES ||--o{ HR_EVENTS : "experimenta"
    EMPLOYEES ||--o{ PROVISIONING_OPERATIONS : "recibe provision"
    HR_EVENTS ||--o{ PROVISIONING_OPERATIONS : "desencadena"
    HR_EVENTS ||--o{ APPROVAL_REQUESTS : "requiere aprobacion"

    USERS {
        uuid id PK
        string username UK
        string email UK
        string hashed_password
        string full_name
        string role
        boolean is_active
        boolean is_superuser
        timestamp created_at
        timestamp last_login
    }

    USER_SESSIONS {
        uuid id PK
        uuid user_id FK
        string session_token UK
        string ip_address
        string user_agent
        boolean is_active
        timestamp created_at
        timestamp expires_at
        timestamp revoked_at
    }

    EMPLOYEES {
        uuid id PK
        string employee_id UK
        string first_name
        string last_name
        string corporate_email UK
        string personal_email
        string department
        string job_title
        string supervisor_email
        string status
        date hire_date
        date termination_date
        timestamp created_at
        timestamp updated_at
    }

    HR_EVENTS {
        uuid id PK
        uuid employee_id FK
        string event_type
        date effective_date
        string status
        string correlation_id UK
        jsonb payload
        jsonb execution_log
        timestamp created_at
        timestamp processed_at
    }

    PROVISIONING_OPERATIONS {
        uuid id PK
        uuid hr_event_id FK
        uuid employee_id FK
        string system_name
        string operation_type
        string target_identifier
        string status
        string error_message
        jsonb request_payload
        jsonb response_payload
        timestamp created_at
        timestamp completed_at
    }

    APPROVAL_REQUESTS {
        uuid id PK
        uuid hr_event_id FK
        string request_type
        string title
        text justification
        string status
        uuid requester_id FK
        uuid approver_id FK
        string approver_comment
        timestamp created_at
        timestamp decided_at
    }

    MODULE_ACCESS_LOG {
        uuid id PK
        uuid user_id FK
        string username
        string module_name
        string action
        string resource_id
        string session_id
        string correlation_id
        string ip_address
        integer duration_seconds
        timestamp timestamp
    }

    SECURITY_INCIDENTS {
        uuid id PK
        string title
        text description
        string severity
        string status
        string system_name
        string detected_by
        timestamp created_at
        timestamp resolved_at
    }
```

---

## 2. Diccionario de Datos

### 2.1 Tabla `users` (Cuentas de Usuarios de la Plataforma)
- **`id`** (`UUID`, PK): Identificador único universal generado automáticamente.
- **`username`** (`VARCHAR(100)`, UNIQUE, NOT NULL): Nombre de usuario utilizado para el inicio de sesión.
- **`email`** (`VARCHAR(255)`, UNIQUE, NOT NULL): Correo electrónico corporativo institucional.
- **`hashed_password`** (`VARCHAR(255)`, NOT NULL): Hash criptográfico seguro generado mediante algoritmo Bcrypt con factor de costo configurable.
- **`full_name`** (`VARCHAR(255)`, NOT NULL): Nombre y apellidos completos del operador.
- **`role`** (`VARCHAR(50)`, NOT NULL): Rol RBAC asignado (`SUPERADMIN`, `IAM_ADMIN`, `IT_OPERATOR`, `HR_ANALYST`, `APPROVER`, `AUDITOR`, `READONLY`).
- **`is_active`** (`BOOLEAN`, DEFAULT `TRUE`): Estado de habilitación de la cuenta en el sistema.
- **`is_superuser`** (`BOOLEAN`, DEFAULT `FALSE`): Bandera para permisos administrativos irrestrictos.
- **`created_at`** (`TIMESTAMP`, NOT NULL): Fecha y hora de creación del registro.
- **`last_login`** (`TIMESTAMP`, NULLABLE): Marca de tiempo del último inicio de sesión exitoso.

### 2.2 Tabla `user_sessions` (Gestión de Sesiones Activas y Revocación)
- **`id`** (`UUID`, PK): Identificador único de sesión.
- **`user_id`** (`UUID`, FK `users.id`, NOT NULL): Identificador del usuario propietario.
- **`session_token`** (`VARCHAR(255)`, UNIQUE, NOT NULL): Token opaco o identificador de sesión.
- **`ip_address`** (`VARCHAR(45)`, NULLABLE): Dirección IPv4 o IPv6 de origen.
- **`user_agent`** (`TEXT`, NULLABLE): Cadena de agente de usuario del navegador cliente.
- **`is_active`** (`BOOLEAN`, DEFAULT `TRUE`): Estado de validez de la sesión actual.
- **`created_at`** (`TIMESTAMP`, NOT NULL): Fecha de inicio de sesión.
- **`expires_at`** (`TIMESTAMP`, NOT NULL): Momento límite de validez.
- **`revoked_at`** (`TIMESTAMP`, NULLABLE): Fecha y hora en la que la sesión fue explícitamente terminada.

### 2.3 Tabla `employees` (Colaboradores de la Organización)
- **`id`** (`UUID`, PK): Identificador interno del colaborador.
- **`employee_id`** (`VARCHAR(50)`, UNIQUE, NOT NULL): Código o número de expediente de RR. HH. (ej. `EMP-00101`).
- **`first_name`** (`VARCHAR(100)`, NOT NULL): Nombres del colaborador.
- **`last_name`** (`VARCHAR(100)`, NOT NULL): Apellidos del colaborador.
- **`corporate_email`** (`VARCHAR(255)`, UNIQUE, NOT NULL): Correo corporativo asignado para la identidad.
- **`personal_email`** (`VARCHAR(255)`, NULLABLE): Correo personal para envío de credenciales iniciales.
- **`department`** (`VARCHAR(100)`, NOT NULL): Departamento organizacional (ej. `Ingeniería`, `Finanzas`).
- **`job_title`** (`VARCHAR(100)`, NOT NULL): Cargo laboral oficial asignado.
- **`supervisor_email`** (`VARCHAR(255)`, NULLABLE): Correo del responsable directo para aprobaciones.
- **`status`** (`VARCHAR(30)`, NOT NULL): Estado laboral (`PENDING`, `ACTIVE`, `SUSPENDED`, `TERMINATED`).
- **`hire_date`** (`DATE`, NOT NULL): Fecha efectiva de ingreso pactada.
- **`termination_date`** (`DATE`, NULLABLE): Fecha efectiva de egreso de la organización.

### 2.4 Tabla `hr_events` (Registro Transaccional de Eventos JML)
- **`id`** (`UUID`, PK): Identificador único del evento JML.
- **`employee_id`** (`UUID`, FK `employees.id`, NOT NULL): Empleado objeto del evento.
- **`event_type`** (`VARCHAR(20)`, NOT NULL): Tipo de ciclo de vida (`JOINER`, `MOVER`, `LEAVER`).
- **`effective_date`** (`DATE`, NOT NULL): Fecha a partir de la cual cobra validez operativa el evento.
- **`status`** (`VARCHAR(30)`, NOT NULL): Estado del flujo (`PENDING`, `APPROVED`, `PROCESSING`, `COMPLETED`, `FAILED`, `CANCELLED`).
- **`correlation_id`** (`VARCHAR(100)`, UNIQUE, NOT NULL): Identificador único de trazabilidad extremo a extremo.
- **`payload`** (`JSONB`, NOT NULL): Estructura de datos completa del evento enviada por RR. HH.
- **`execution_log`** (`JSONB`, NULLABLE): Bitácora estructurada de pasos y respuestas de los adaptadores IAM.

### 2.5 Tabla `provisioning_operations` (Operaciones Atómicas de Aprovisionamiento)
- **`id`** (`UUID`, PK): Identificador de la operación elemental.
- **`hr_event_id`** (`UUID`, FK `hr_events.id`, NOT NULL): Evento JML que ordenó la operación.
- **`employee_id`** (`UUID`, FK `employees.id`, NOT NULL): Empleado afectado.
- **`system_name`** (`VARCHAR(50)`, NOT NULL): Sistema de destino (`ENTRA_ID`, `ACTIVE_DIRECTORY`, `GOOGLE_WORKSPACE`).
- **`operation_type`** (`VARCHAR(50)`, NOT NULL): Acción efectuada (`CREATE_USER`, `DISABLE_USER`, `ASSIGN_GROUP`, `REVOKE_GROUP`, `REVOKE_TOKENS`, `ASSIGN_LICENSE`).
- **`target_identifier`** (`VARCHAR(255)`, NOT NULL): Identificador en el sistema destino (UPN, DN, email).
- **`status`** (`VARCHAR(30)`, NOT NULL): Estado (`PENDING`, `IN_PROGRESS`, `SUCCESS`, `FAILED`).
- **`error_message`** (`TEXT`, NULLABLE): Descripción del fallo si la operación no fue exitosa.
- **`request_payload`** (`JSONB`, NULLABLE): Parámetros enviados a la API del proveedor de identidad.
- **`response_payload`** (`JSONB`, NULLABLE): Respuesta devuelta por el proveedor de identidad.

### 2.6 Tabla `approval_requests` (Gobernanza y Separación de Funciones)
- **`id`** (`UUID`, PK): Identificador único de solicitud.
- **`hr_event_id`** (`UUID`, FK `hr_events.id`, NULLABLE): Evento JML asociado si procede.
- **`request_type`** (`VARCHAR(50)`, NOT NULL): Tipo de requerimiento (`JOINER_ONBOARDING`, `MOVER_PRIVILEGE_CHANGE`, `PRIVILEGED_ACCESS`).
- **`title`** (`VARCHAR(255)`, NOT NULL): Resumen conciso del requerimiento.
- **`justification`** (`TEXT`, NOT NULL): Justificación técnica/empresarial requerida para auditoría.
- **`status`** (`VARCHAR(30)`, NOT NULL): Estado (`PENDING`, `APPROVED`, `REJECTED`, `EXPIRED`).
- **`requester_id`** (`UUID`, FK `users.id`, NOT NULL): Usuario que formula la solicitud.
- **`approver_id`** (`UUID`, FK `users.id`, NULLABLE): Usuario con rol autorizador que emitió la resolución.
- **`approver_comment`** (`TEXT`, NULLABLE): Observaciones del aprobador al resolver.

### 2.7 Tabla `module_access_log` (Bitácora Inmutable de Auditoría Criptográfica)
- **`id`** (`UUID`, PK): Identificador de registro de auditoría.
- **`user_id`** (`UUID`, FK `users.id`, NULLABLE): Usuario actor si fue autenticado.
- **`username`** (`VARCHAR(100)`, NULLABLE): Nombre del usuario en el instante del evento.
- **`module_name`** (`VARCHAR(100)`, NOT NULL): Módulo o servicio impactado (`auth`, `provisioning`, `employees`).
- **`action`** (`VARCHAR(100)`, NOT NULL): Acción efectuada (`LOGIN_SUCCESS`, `CREATE_USER`, `REVOKE_PRIVILEGES`).
- **`resource_id`** (`VARCHAR(255)`, NULLABLE): Recurso específico mutado o consultado.
- **`session_id`** (`VARCHAR(100)`, NULLABLE): Correlación con la sesión web del usuario.
- **`correlation_id`** (`VARCHAR(100)`, NULLABLE): Correlación con el flujo JML distribuido.
- **`ip_address`** (`VARCHAR(45)`, NULLABLE): Dirección de red de origen.
- **`duration_seconds`** (`INTEGER`, DEFAULT 0): Tiempo de procesamiento invertido en la tarea.
- **`timestamp`** (`TIMESTAMP`, NOT NULL): Marca temporal inmutable UTC.

---

## 3. Integridad Referencial y Restricciones de Ciberseguridad

1. **Restricción de Separación de Funciones (SoD)**:
   - Se valida a nivel de servicio y base de datos que `approval_requests.requester_id != approval_requests.approver_id`. Ningún colaborador puede aprobar sus propias solicitudes de acceso o provisionamiento.
2. **Índices de Alto Rendimiento**:
   - `hr_events (correlation_id)`: Búsqueda inmediata de trazas en auditorías.
   - `provisioning_operations (hr_event_id, system_name)`: Reconciliaciones concurrentes sin bloqueos de tabla.
   - `module_access_log (timestamp, module_name)`: Filtrado ágil de bitácoras por ventana temporal para cumplimiento ISO/IEC 27001.

