# n8n Automation Workflows — JML Security Automation Platform

Este directorio contiene los flujos de orquestación de **n8n** diseñados para operar de forma desacoplada con el backend de FastAPI de la plataforma JML (Joiner–Mover–Leaver).

---

## 1. Inventario de Flujos de Automatización

| Archivo | Nombre del Flujo | Tipo de Disparador | Propósito Principal |
| :--- | :--- | :--- | :--- |
| `01_joiner_workflow.json` | **Joiner Onboarding Workflow** | Webhook POST (`/webhook/jml-joiner`) | Alta de nuevos colaboradores, validación de fecha efectiva, orquestación de aprovisionamiento en Entra ID / AD / Google Workspace y auditoría. |
| `02_mover_workflow.json` | **Mover Role Change Workflow** | Webhook POST (`/webhook/jml-mover`) | Transición de puesto/departamento, revocación diferencial de privilegios obsoletos, asignación de nuevos roles y prevención de acumulación. |
| `03_leaver_workflow.json` | **Leaver Offboarding Workflow** | Webhook POST (`/webhook/jml-leaver`) | Baja de colaboradores, revocación inmediata de sesiones activas (OAuth/OIDC tokens), suspensión no destructiva de cuentas y preservación legal. |
| `04_error_retry_workflow.json` | **Error Handling & Retry** | Webhook POST (`/webhook/jml-retry-handler`) | Gestión de fallos de red/API con backoff exponencial ($30s, 60s, 120s$), escalamiento a incidentes tras 3 reintentos fallidos. |
| `05_reconciliation_workflow.json` | **Scheduled Reconciliation** | Cron Trigger (`0 2 * * 0` domingos 02:00) | Auditoría periódica contra proveedores de identidad para detectar cuentas huérfanas, cuentas zombi y privilegios residuales. |
| `06_alerts_notification_workflow.json` | **Security Alerts Dispatcher** | Webhook POST (`/webhook/jml-alerts`) | Clasificador por severidad (CRITICAL, HIGH, MEDIUM, LOW) con despacho multicanal a Slack, Teams, Correo y SIEM. |

---

## 2. Variables de Entorno Requeridas en n8n

Para ejecutar estos flujos, configure las siguientes variables en el contenedor o instancia de n8n:

```env
# URL base de la API FastAPI de JML
BACKEND_API_URL=http://backend:8000

# Secreto para validar autenticidad de Webhooks entrantes de RR.HH.
JML_WEBHOOK_SECRET=jml-super-secure-webhook-secret-2026

# Conexión directa a PostgreSQL para logs de auditoría n8n
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=jmldb
POSTGRES_USER=jml_admin
POSTGRES_PASSWORD=jml_secure_password_2026

# Slack Webhooks / Bot Tokens para alertas operativas
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
SLACK_ALERT_CHANNEL=#security-alerts
```

---

## 3. Instrucciones de Importación en n8n

1. Ingrese a la interfaz web de n8n (por defecto `http://localhost:5678`).
2. Vaya a **Workflows** > botón **Add Workflow** o el menú de tres puntos `...` > **Import from File**.
3. Seleccione uno a uno los archivos `.json` ubicados en `n8n/workflows/`.
4. En cada flujo importado:
   - Configure las credenciales de tipo **Header Auth** llamadas `JML Backend Auth` con el header `Authorization: Bearer <TOKEN_DE_SERVICIO>`.
   - Configure las credenciales de **Postgres** vinculándolas a la base de datos de la plataforma.
   - Configure las credenciales de **Slack** o el webhook correspondiente si desea recibir alertas en tiempo real.
5. Active el interruptor **Active** (de gris a verde) para poner en marcha los listeners de webhooks y el programador cron.

---

## 4. Reglas Arquitectónicas y Separación de Responsabilidades

- **FastAPI**: Ejecuta la lógica central de negocio, autorizaciones RBAC, verificación de SoD (Separación de Funciones), persistencia transaccional y aplicación del principio de mínimo privilegio.
- **n8n**: Actúa como bus de orquestación reactivo, ejecutando playbooks de integración, invocando los endpoints REST autenticados de FastAPI y distribuyendo alertas a sistemas de comunicación empresarial.
- **Cero Lógica Duplicada**: n8n delega las decisiones de acceso en el motor JML de FastAPI (`/api/v1/hr-events/{id}/execute`), garantizando que toda mutación de permisos pase por los mismos controles criptográficos y de auditoría.

