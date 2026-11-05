# Arquitectura del Sistema — JML Security Automation Platform

## 1. Visión General de la Solución

La plataforma **JML Security Automation Platform** implementa una arquitectura modular de nivel empresarial desacoplada en cuatro capas fundamentales, diseñada para automatizar y auditar el ciclo de vida completo de identidades y accesos (Joiner–Mover–Leaver) bajo estándares de **Ciberseguridad Zero Trust** y controles de **ISO/IEC 27001:2022**.

---

## 2. Diagrama de Arquitectura de Alto Nivel

```mermaid
flowchart TB
    subgraph Users ["Usuarios & Actores"]
        HR["Analista de RR. HH."]
        IT["Operador de TI"]
        APPROVER["Aprobador / Gerente"]
        AUDITOR["Auditor / Oficial de Seguridad"]
        ADMIN["Administrador IAM"]
    end

    subgraph Presentation ["Capa de Presentación (Frontend)"]
        UI["Portal React 18 + TypeScript + Vite + Tailwind CSS"]
        ROUTER["React Router v6 + Auth Context + RBAC Guards"]
        QUERY["TanStack Query (Caché & Mutaciones Asíncronas)"]
        UI --> ROUTER --> QUERY
    end

    subgraph API_Layer ["Capa de Servicios de Negocio (FastAPI Backend)"]
        FASTAPI["FastAPI 0.115+ (ASGI Framework)"]
        AUTH_SVC["Servicio Auth & JWT (HMAC-SHA256 / OIDC)"]
        RBAC_SVC["Control de Acceso Basado en Roles (RBAC + SoD)"]
        JML_ENGINE["Motor JML (Joiner, Mover Delta, Leaver Suspension)"]
        RECON_SVC["Servicio de Reconciliación (Orphan & Zombie Accounts)"]
        REPORT_SVC["Generador de Reportes (PDF, DOCX, XLSX)"]
        AI_SVC["Servicio de IA Explicativa & Detección de Anomalías"]
        AUDIT_SVC["Servicio de Auditoría Criptográfica Inmutable"]
        
        FASTAPI --> AUTH_SVC
        FASTAPI --> RBAC_SVC
        FASTAPI --> JML_ENGINE
        FASTAPI --> RECON_SVC
        FASTAPI --> REPORT_SVC
        FASTAPI --> AI_SVC
        FASTAPI --> AUDIT_SVC
    end

    subgraph Automation_Layer ["Capa de Orquestación & Automatización (n8n)"]
        N8N["n8n Workflow Engine"]
        WF_JOINER["01. Joiner Workflow"]
        WF_MOVER["02. Mover Workflow"]
        WF_LEAVER["03. Leaver Workflow"]
        WF_RETRY["04. Error & Backoff Retry"]
        WF_RECON["05. Scheduled Recon Scan"]
        WF_ALERTS["06. Alert Dispatcher"]

        N8N --> WF_JOINER
        N8N --> WF_MOVER
        N8N --> WF_LEAVER
        N8N --> WF_RETRY
        N8N --> WF_RECON
        N8N --> WF_ALERTS
    end

    subgraph Data_Layer ["Capa de Persistencia Transaccional (PostgreSQL)"]
        PG[(PostgreSQL 16 Database)]
        MODELS["Tablas: users, employees, hr_events, provisioning_ops, audit_logs, security_incidents"]
        PG --- MODELS
    end

    subgraph IAM_Systems ["Capa de Integración de Identidades (IAM)"]
        ENTRA["Microsoft Entra ID / M365 (MS Graph API)"]
        AD["Active Directory On-Premises (LDAPS / TLS 636)"]
        GW["Google Workspace (Google Admin SDK Directory API)"]
        MOCK_IAM["Simulador Stateful IAM (Desarrollo & Sandbox)"]
    end

    Users --> UI
    UI -->|REST JSON + JWT Bearer| FASTAPI
    N8N -->|Webhooks & REST Calls| FASTAPI
    FASTAPI -->|Persistencia Transaccional| PG
    FASTAPI -->|Adaptadores IAM Normalizados| IAM_Systems
    JML_ENGINE -->|Disparo de Eventos| N8N
```

---

## 3. Diagramas de Secuencia de Procesos JML

### 3.1 Proceso JOINER (Alta de Colaborador)

```mermaid
sequenceDiagram
    autonumber
    actor HR as Analista RR. HH.
    participant API as FastAPI Backend
    participant DB as PostgreSQL
    participant N8N as n8n Engine
    participant IAM as Adaptadores IAM (Entra ID, AD, GW)
    actor OP as Operador TI / Aprobador

    HR->>API: POST /api/v1/hr-events (Type: JOINER, Hire Date, Cargo, Perfil)
    API->>DB: Almacenar evento en estado PENDING
    API->>API: Evaluar Política de Separación de Funciones (SoD)
    alt Requiere Aprobación
        API->>DB: Crear Solicitud de Aprobación
        API-->>HR: 201 Created (Status: PENDING_APPROVAL)
        OP->>API: POST /api/v1/approvals/{id}/approve
        API->>DB: Actualizar estado a APPROVED
    end
    API->>N8N: Webhook /webhook/jml-joiner (Payload validado)
    N8N->>N8N: Validar Fecha Efectiva (Evitar activación prematura)
    N8N->>API: POST /api/v1/hr-events/{id}/execute
    API->>IAM: Create User Account & Set Initial Complex Password
    IAM-->>API: Confirmación de Creación (UPN, ObjectGUID)
    API->>IAM: Assign Standard Department Security Groups & M365 License
    IAM-->>API: Confirmación de Membresías
    API->>DB: Insertar ProvisioningOperation (SUCCESS) & AuditLog
    API->>DB: Actualizar Empleado (Status: ACTIVE)
    N8N->>OP: Notificación de Alta Exitosa (Slack / Email)
```

---

### 3.2 Proceso MOVER (Transición de Puesto y Cálculo Diferencial de Privilegios)

```mermaid
sequenceDiagram
    autonumber
    actor HR as Analista RR. HH.
    participant API as FastAPI Backend
    participant Engine as Motor JML (Delta Engine)
    participant IAM as Adaptadores IAM
    participant DB as PostgreSQL

    HR->>API: POST /api/v1/hr-events (Type: MOVER, New Department, New Job Title)
    API->>Engine: Calcular Diferencial de Permisos
    Engine->>IAM: Consultar Grupos y Licencias Actuales (Estado Actual: S1)
    IAM-->>Engine: Permisos Actuales: [G_Ventas, G_CRM, G_ReportesFinanzas]
    Engine->>Engine: Determinar Permisos Objetivo (Estado Meta: S2)
    Note over Engine: Estado Meta: [G_Finanzas, G_ERP, G_ReportesFinanzas]
    Engine->>Engine: Calcular Delta: A_Revocar = S1 \ S2, A_Asignar = S2 \ S1
    Note over Engine: A Revocar: [G_Ventas, G_CRM]<br/>A Asignar: [G_Finanzas, G_ERP]
    Engine->>IAM: Revocar Privilegios Obsoletos (G_Ventas, G_CRM)
    IAM-->>Engine: Confirmación de Revocación Exitosa
    Engine->>IAM: Asignar Nuevos Privilegios (G_Finanzas, G_ERP)
    IAM-->>Engine: Confirmación de Asignación Exitosa
    Engine->>DB: Registrar Evidencias de Auditoría (Antes vs Después)
    DB-->>API: Transacción Confirmada
    API-->>HR: 200 OK (Mover procesado sin acumulación injustificada)
```

---

### 3.3 Proceso LEAVER (Baja de Colaborador y Preservación Legal)

```mermaid
sequenceDiagram
    autonumber
    actor HR as Analista RR. HH.
    participant API as FastAPI Backend
    participant Engine as Motor JML (Offboarding)
    participant IAM as Adaptadores IAM
    participant DB as PostgreSQL
    actor SecOps as Security Operations

    HR->>API: POST /api/v1/hr-events (Type: LEAVER, Effective Date)
    API->>Engine: Ejecutar Offboarding Inmediato
    Engine->>IAM: Revoke All Active OAuth / OIDC Refresh Tokens
    IAM-->>Engine: Sesiones Web y Tokens Invalidados Inmediatamente
    Engine->>IAM: Disable User Account (Non-Destructive Suspension)
    IAM-->>Engine: Cuenta Deshabilitada (Buzón y Onedrive Preservados)
    Engine->>IAM: Remove All Sensitive Group Memberships
    IAM-->>Engine: Grupos de Acceso Revocados
    Engine->>DB: Actualizar Empleado (Status: TERMINATED)
    Engine->>DB: Generar Registro Criptográfico de Auditoría
    API->>SecOps: Alerta de Baja Completada (Audit Trail ID)
```

---

## 4. Principios Arquitectónicos y Restricciones de Ciberseguridad

1. **Desacoplamiento de Responsabilidades**:
   - `FastAPI`: Reglas de negocio, modelo transaccional, persistencia PostgreSQL, verificación RBAC, validación de SoD y generación de reportes oficiales.
   - `n8n`: Orquestador de eventos, manejo de reintentos con espera asíncrona y despacho multicanal de notificaciones.
2. **Zero Trust & Principio de Mínimo Privilegio**:
   - Ninguna cuenta posee privilegios por defecto que no estén estrictamente definidos en la matriz de perfiles del cargo.
   - Todo cambio de rol revoca de manera obligatoria los accesos del rol anterior antes de conceder los nuevos.
3. **Rol Estricto de la Inteligencia Artificial**:
   - La IA implementada en la plataforma es **estrictamente de soporte analítico y explicativo**.
   - **Bajo ninguna circunstancia la IA puede modificar roles, crear cuentas ni revocar accesos de forma autónoma**. Todas las acciones operativas requieren invocación tipada de los servicios autorizados.

