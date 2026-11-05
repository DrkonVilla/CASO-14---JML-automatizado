# Descripción Técnica de la Plataforma JML Security Automation (Caso 14)
**Evaluación de Arquitectura de Software, Seguridad IAM y Orquestación de Identidades**

---

## 1. Resumen Ejecutivo y Alcance del Sistema

La plataforma **JML Security Automation** (Caso 14) es una solución integral de gobernanza, automatización y seguridad para el ciclo de vida de identidades y accesos (*Identity and Access Management* - IAM), implementando el paradigma **Joiner–Mover–Leaver (JML)**. Su propósito primario consiste en eliminar las brechas operativas, el arrastre de privilegios (*privilege creep*), las cuentas huérfanas y el retardo en el aprovisionamiento/desaprovisionamiento de accesos corporativos, alineándose rigurosamente con los controles de la norma internacional **ISO/IEC 27001:2022** y los principios rectores de **Zero Trust Architecture** (NIST SP 800-207).

El sistema opera bajo un esquema desacoplado y orientado a eventos, integrando un backend de alto rendimiento en FastAPI, una base de datos relacional PostgreSQL con restricciones de integridad transaccional, un motor distribuido de flujos de trabajo en n8n, y una interfaz de usuario reactiva desarrollada en React 18 / TypeScript.

---

## 2. Arquitectura Tecnológica Realmente Implementada

La arquitectura global del software responde a un patrón de **Microservicios Orquestados por Eventos**, estructurado en cuatro contenedores Docker interconectados mediante una red privada virtual (`jml_network`):

```mermaid
flowchart TD
    subgraph Frontend ["Capa de Presentación"]
        UI["React 18 + Vite + Tailwind CSS\n(Puerto 3001)"]
    end

    subgraph Backend ["Capa de Servicios y Negocio (FastAPI)"]
        API["FastAPI REST Engine\n(Puerto 8000)"]
        AUTH["Auth & RBAC Service\n(JWT HS256 + Session Tracker)"]
        JML_CORE["JML Orchestration Engine\n(Deterministic Rules & SoD)"]
        MOCK_IAM["MockIAMAdapter (Stateful)\n(Entra ID, AD, Google Workspace)"]
        AUDIT["Audit & Telemetry Service\n(Correlación UUIDv4 + Hash Chain)"]
        AI_MOD["AI Anomaly Scanner & RAG\n(Heurística + Base ISO 27001)"]
    end

    subgraph Orchestrator ["Capa de Orquestación y Automatización"]
        N8N["n8n Workflow Engine\n(Puerto 5678, Node.js)"]
    end

    subgraph Database ["Capa de Persistencia"]
        PG[("PostgreSQL 15 Relational DB\n(Puerto 5433 / jmldb)")]
    end

    UI -->|HTTPS / REST API| API
    API --> AUTH
    API --> JML_CORE
    API --> AUDIT
    API --> AI_MOD
    API --> PG
    JML_CORE --> MOCK_IAM
    JML_CORE <-->|Webhooks REST + HMAC/x-jml-api-key| N8N
    N8N -->|Callback API REST| API
```

### Componentes de Infraestructura

1. **`jml_backend` (FastAPI / Python 3.10)**:
   - Framework asíncrono ASGI (Uvicorn).
   - Mapeo objeto-relacional mediante SQLAlchemy 2.0.
   - Validación y serialización estricta de esquemas mediante Pydantic v2.
   - Gestión de sesiones con control de caducidad e invalidación concurrente.

2. **`jml_postgres` (PostgreSQL 15 Alpine)**:
   - Almacenamiento persistente transaccional (ACID).
   - Control estricto de claves foráneas con políticas de eliminación restringida (`RESTRICT` / `CASCADE` controlado).
   - Índices en columnas de correlación, identificadores de cuenta y marcas temporales para consultas forenses en tiempo real.

3. **`jml_n8n` (n8n v1.33.1 / Node.js)**:
   - Motor de orquestación gráfica de flujos de trabajo (*Workflow Orchestrator*).
   - Expone *webhooks* protegidos mediante secreto compartido en cabeceras HTTP (`x-jml-api-key`).
   - Implementa reintentos automáticos, captura de excepciones, y llamadas de retorno bidireccionales hacia la API del backend.

4. **`jml_frontend` (Vite / React 18 / TypeScript)**:
   - Interfaz web interactiva (Single Page Application).
   - Estado de autenticación centralizado y almacenamiento seguro de token de acceso.
   - Componentes modulares con Tailwind CSS y soporte de descarga directa de evidencias binarias (PDF, DOCX, XLSX).

---

## 3. Módulos y Funcionalidades Operativas

La plataforma se organiza en siete subsistemas funcionales:

### 3.1. Gestión de Empleados y Eventos de RR. HH. (`/api/v1/hr-events`, `/api/v1/employees`)
- Registro de colaboradores con metadatos organizacionales (departamento, cargo, fecha de contratación, correo corporativo).
- Ingestión de eventos del ciclo de vida:
  - `JOINER`: Solicitud de alta de identidad.
  - `MOVER`: Solicitud de cambio de rol o área con especificación de destino.
  - `LEAVER`: Solicitud de rescisión contractual o renuncia con fecha de corte inmediata o programada.
- Asignación de un `correlation_id` (UUIDv4) desde la creación del evento, propagado a través de todo el flujo de ejecución.

### 3.2. Motor de Aprovisionamiento e Identidad (`/api/v1/provisioning`)
- Cálculo determinista de perfiles de acceso según departamento y puesto de trabajo (RBAC basado en catálogos de privilegios preconfigurados).
- Creación, modificación y suspensión de cuentas de usuario en las plataformas objetivo.
- Ejecución de la **verificación posterior de aprovisionamiento** (*Post-Provisioning Verification*): consulta activa a los conectores para corroborar que el estado del objeto en el repositorio destino coincide exactamente con la directiva emitida.

### 3.3. Gobernanza, Aprobaciones y Segregación de Funciones (`/api/v1/approvals`)
- Flujo formal de aprobación para transacciones que involucren privilegios elevados.
- **Prevención estricta de auto-aprobación**: Un usuario autenticado no puede aprobar solicitudes donde figure como solicitante o beneficiario.
- Registro inmutable de la decisión de aprobación/rechazo, justificación textual y firma del operador.

### 3.4. Gestión de Incidencias de Ciberseguridad (`/api/v1/incidents`)
- Registro centralizado de alertas e incidentes originados por desviaciones en aprovisionamiento, fallos de conectores o hallazgos de cuentas huérfanas.
- Estados de gestión: `OPEN`, `IN_TRIAGE`, `RESOLVED`, `CLOSED`.
- Asignación de nivel de severidad (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) y acciones correctivas directas vinculadas.

### 3.5. Auditoría Forense y Telemetría (`/api/v1/audit`)
- Trazabilidad integral de cada acción administrativa y de sistema.
- Registro de: timestamp UTC, dirección IP de origen, identificador de usuario, recurso afectado, acción realizada (`CREATE`, `UPDATE`, `DELETE`, `EXECUTE`, `VERIFY`), estado (`SUCCESS`, `FAILURE`) y metadatos en formato JSON.
- Correlación unívoca entre la llamada HTTP, la ejecución del workflow en n8n y las modificaciones en base de datos.

### 3.6. Motor de Informes y Evidencias de Cumplimiento (`/api/v1/reports`)
- Generación bajo demanda de reportes de auditoría en formatos PDF, Microsoft Word (.docx) y Microsoft Excel (.xlsx).
- Tipologías de reporte:
  - **Resumen Ejecutivo JML**: Métricas de altas, transferencias y bajas, cumplimiento de SLA y postura de riesgo.
  - **Auditoría de Cuentas Huérfanas y Accesos Residuales**: Detalle forense de identidades sin dueño activo y desalineaciones de privilegios conforme a ISO 27001.
  - **Métricas de SLA y Ahorro Operativo**: Estimación cuantitativa de tiempos invertidos frente al aprovisionamiento manual tradicional.

### 3.7. Módulo de Inteligencia Artificial y Asistencia Operativa (`/api/v1/ai`)
- **Escáner Heurístico de Desviaciones de Acceso**:
  - Análisis analítico sobre la base histórica de eventos y cuentas activas.
  - Detección de patrones de *Privilege Creep* (usuarios con más de tres promociones consecutivas cuyos permisos del rol anterior siguen activos).
  - Identificación de cuentas "zombi" (cuentas en estado activo vinculadas a empleados con estado `TERMINATED`).
  - Detección de fallos reiterados de aprovisionamiento.
- **Asistente Operativo RAG (Retrieval-Augmented Generation)**:
  - Base de conocimiento local estructurada en base a la norma ISO/IEC 27001:2022 y guías de arquitectura JML.
  - **Salvaguarda Crítica de Ciberseguridad / No-Autonomía**: Las respuestas de la IA actúan exclusivamente como recomendación técnica para el operador. El sistema prohíbe taxativamente que la IA altere de forma directa o autónoma permisos, roles o configuraciones del sistema.

---

## 4. Modelo de Datos Relacional

El modelo relacional está normalizado en Tercera Forma Normal (3NF) y comprende las siguientes entidades clave:

```mermaid
erDiagram
    DEPARTMENT ||--o{ EMPLOYEE : "pertenece"
    POSITION ||--o{ EMPLOYEE : "ocupa"
    EMPLOYEE ||--o{ HR_EVENT : "origina"
    EMPLOYEE ||--o{ ACCOUNT : "posee"
    HR_EVENT ||--o{ WORKFLOW_EXECUTION : "desencadena"
    WORKFLOW_EXECUTION ||--o{ WORKFLOW_STEP : "contiene"
    ACCOUNT ||--o{ ACCOUNT_ENTITLEMENT : "tiene asignado"
    IDENTITY_TARGET ||--o{ ACCOUNT : "gestiona"
    USER ||--o{ AUDIT_LOG : "realiza"
    USER ||--o{ USER_SESSION : "inicia"

    EMPLOYEE {
        int id PK
        string employee_number UK
        string first_name
        string last_name
        string email UK
        string national_id UK
        string status
        date hire_date
        date termination_date
    }

    HR_EVENT {
        int id PK
        string correlation_id UK
        string event_type
        date effective_date
        string status
        json payload
    }

    WORKFLOW_EXECUTION {
        int id PK
        int hr_event_id FK
        string execution_engine
        string status
        float duration_seconds
        datetime started_at
        datetime completed_at
    }

    WORKFLOW_STEP {
        int id PK
        int workflow_execution_id FK
        string step_name
        string target_system
        string status
        json input_payload
        json output_payload
    }

    ACCOUNT {
        int id PK
        int employee_id FK
        int target_id FK
        string account_identifier
        string status
        datetime last_reconciled_at
    }
```

---

## 5. Workflows de Orquestación en n8n

El motor n8n gestiona seis flujos automatizados de misión crítica:

1. **`01_joiner_workflow.json`**:
   - Recibe evento vía Webhook POST (`/webhook/jml-joiner`).
   - Verifica existencia del registro de empleado.
   - Dispara aprovisionamiento secuencial en Microsoft Entra ID, Active Directory y Google Workspace.
   - Aplica validación post-creación y notifica al backend el resultado final con firma de éxito.

2. **`02_mover_workflow.json`**:
   - Recibe Webhook POST (`/webhook/jml-mover`) con datos de nuevo cargo y área.
   - Ejecuta el **Algoritmo de Cálculo Diferencial de Permisos**:
     $$\Delta_{\text{grant}} = P_{\text{target}} \setminus P_{\text{current}}$$
     $$\Delta_{\text{revoke}} = P_{\text{current}} \setminus P_{\text{target}}$$
   - Retira inmediatamente privilegios no requeridos por el nuevo cargo (prevención de *Privilege Creep*).
   - Otorga nuevos derechos específicos y actualiza membresías en grupos de seguridad.

3. **`03_leaver_workflow.json`**:
   - Recibe Webhook POST (`/webhook/jml-leaver`).
   - Ejecuta protocolo de **Desaprovisionamiento Defensivo**:
     1. Revocación instantánea de sesiones OAuth2 y tokens JWT activos.
     2. Deshabilitación de cuentas en los tres proveedores IAM.
     3. Eliminación de pertenencia a grupos de seguridad y roles administrativos.
     4. Conmutación del estado del empleado a `TERMINATED`.
     5. Cierre de tickets de autorización asociados.

4. **`04_error_retry_workflow.json`**:
   - Gestor de contingencias ante fallos intermitentes de red o API en conectores.
   - Implementa política de reintento exponencial (*Exponential Backoff*) con un máximo de 3 iteraciones.
   - En caso de fallo definitivo, genera automáticamente un incidente de ciberseguridad clasificado en `/api/v1/incidents`.

5. **`05_reconciliation_workflow.json`**:
   - Tarea periódica de conciliación activa entre el estado de base de datos y los repositorios IAM conectados.
   - Identifica desvíos no autorizados realizados fuera del sistema (*out-of-band changes*).

6. **`06_alerts_notification_workflow.json`**:
   - Envío de notificaciones inmediatas a canales de seguridad (correo, webhook de SOC) ante intentos fallidos de aprovisionamiento o violaciones de políticas.

---

## 6. Conectores IAM y Modo de Simulación Confiable

Para cumplir estrictamente con los principios de reproducibilidad científica y evitar afectaciones o violaciones de términos en entornos corporativos reales, el sistema implementa la arquitectura de conectores desacoplados basada en el patrón **Adapter**:

- **`MockIAMAdapter`**: Simula con fidelidad el comportamiento de las APIs de:
  1. **Microsoft Graph API / Entra ID** (creación de usuarios, licencias M365, asignación de roles Azure AD).
  2. **Active Directory Domain Services / LDAP** (DN, sAMAccountName, membresía en Security Groups on-premises).
  3. **Google Workspace Admin SDK / Directory API** (Google Accounts, Organization Units, 2-Step Verification enforcement).
- **Mecanismo de Persistencia y Sincronización**: A diferencia de *mocks* volátiles en memoria RAM, el conector sincroniza su estado de forma bidireccional con la tabla `accounts` y `account_entitlements` en PostgreSQL (`_sync_from_db()`), garantizando que un usuario aprovisionado en una fase anterior persista de forma fiel en evaluaciones posteriores de transferencia (Mover) o baja (Leaver).
- **Verificación Zero Trust**: Los métodos `verify_account_status()` y `verify_entitlements()` ejecutan una consulta de sondeo independiente contra el estado interno del conector, simulando una auditoría en línea del directorio destino antes de certificar la finalización del flujo.

---

## 7. Controles de Seguridad y Alineación Normativa

La solución materializa controles técnicos específicos conforme a la norma **ISO/IEC 27001:2022**:

| Control ISO 27001:2022 | Denominación del Control | Implementación en Plataforma JML |
| :--- | :--- | :--- |
| **A.5.15** | Control de Acceso (*Access Control*) | RBAC determinista basado en matrices departamento-puesto. Principio de mínimo privilegio (PoLP). |
| **A.5.16** | Gestión de Identidades (*Identity Management*) | Ciclo integral Joiner-Mover-Leaver unificado con trazabilidad de identificador único corporativo. |
| **A.5.18** | Derechos de Acceso (*Access Rights*) | Cálculo diferencial en Movers y revocación total e inmediata en Leavers sin tolerancia a accesos residuales. |
| **A.8.15** | Registro de Eventos (*Logging*) | Bitácora auditable centralizada, correlación con UUIDv4, protección contra sobreescritura e invalidación de sesiones. |

---

## 8. Salvaguardas de Inteligencia Artificial

Con el objetivo de cumplir con los lineamientos éticos y de seguridad para sistemas de soporte a decisiones en ciberseguridad:
1. **Determinismo vs. Probabilidad**: Todas las decisiones de provisión, modificación o retiro de derechos son ejecutadas **estrictamente por motores deterministas de reglas de negocio**.
2. **Rol de la IA**: El modelo de IA está confinado a tareas de **análisis heurístico posterior (detección de anomalías)** y **asistencia explicativa (RAG)**.
3. **Ausencia de Autonomía de Escalado**: No existe ninguna ruta de código o interfaz donde un output de IA pueda disparar un comando de concesión o revocación sin intervención y validación humana aprobada (*Human-in-the-Loop*).

