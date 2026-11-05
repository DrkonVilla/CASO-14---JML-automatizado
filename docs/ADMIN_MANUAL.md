# Manual del Administrador — JML Security Automation Platform

Este manual describe los procedimientos operativos y de mantenimiento destinados a los **Superadministradores** y **Administradores IAM** de la plataforma.

---

## 1. Gestión de Usuarios y Asignación de Roles RBAC

1. Ingrese a la plataforma con una cuenta autorizada con rol `SUPERADMIN` o `IAM_ADMIN`.
2. Diríjase a la sección **Usuarios** en la barra lateral.
3. Para dar de alta un nuevo operador:
   - Presione **+ Nuevo Usuario**.
   - Defina el nombre de usuario (`username`), correo institucional, nombre completo y contraseña inicial temporal.
   - Seleccione el rol RBAC pertinente:
     - `SUPERADMIN`: Control total del sistema e infraestructura.
     - `IAM_ADMIN`: Gestión de integraciones y resolución de incidencias.
     - `IT_OPERATOR`: Monitoreo y reintento de operaciones.
     - `HR_ANALYST`: Registro de eventos de personal.
     - `APPROVER`: Autorización de solicitudes de acceso.
     - `AUDITOR`: Inspección de evidencias de cumplimiento.
     - `READONLY`: Solo lectura de métricas agregadas.
4. Para bloquear o revocar el acceso a un operador:
   - Desactive la casilla **Activo** o seleccione **Revocar Sesiones Activas**. Dicha acción invalidará en tiempo real todos los tokens JWT emitidos para ese usuario.

---

## 2. Configuración y Diagnóstico de Conectores IAM

1. Ingrese a **Sistemas Conectados** en el menú de navegación.
2. La plataforma monitorea el estado de tres sistemas de identidad principales:
   - **Microsoft Entra ID (Azure AD) / M365:** Conexión vía Microsoft Graph REST API.
   - **Active Directory On-Premises:** Conexión vía protocolo seguro LDAPS (puerto 636 TLS).
   - **Google Workspace:** Conexión vía Google Admin SDK Directory API.
3. Para validar la salud de un conector:
   - Presione el botón **Probar Conexión**.
   - El sistema enviará una consulta de sondeo autenticada (`GET /organization` o `LDAP search rootDSE`).
   - El panel mostrará la latencia en milisegundos, el estado (`CONNECTED`, `DEGRADED`, `DISCONNECTED`) y la versión de API detectada.

---

## 3. Escaneo de Reconciliación y Gestión de Cuentas Huérfanas

1. Diríjase a **Incidentes de Seguridad** o active el disparador manual de reconciliación en **Playbooks**.
2. Presione **Ejecutar Escaneo de Reconciliación**:
   - El motor compara el padrón consolidado de empleados en estado `ACTIVE` contra el listado de usuarios existentes en los proveedores IAM.
   - **Cuentas Huérfanas (*Orphan Accounts*):** Cuentas existentes en Entra ID o AD que no tienen ningún colaborador de RR. HH. asociado.
   - **Cuentas Zombi (*Zombie Accounts*):** Cuentas que permanecen activas en los sistemas a pesar de que el colaborador figura como `TERMINATED` en RR. HH.
   - **Privilegios Residuales:** Membresías a grupos sensibles que no corresponden al cargo actual del colaborador.
3. Si el escaneo arroja discrepancias, el sistema genera de forma automática incidentes de seguridad con severidad `HIGH` o `CRITICAL` en la tabla `security_incidents`, notificando a los canales de alerta configurados.

---

## 4. Gestión de Fallos Operativos y Reintentos (Backoff)

Cuando una operación atómica de aprovisionamiento falla debido a cortes intermitentes de red o indisponibilidad temporal de una API externa:
1. La operación queda registrada con estado `FAILED` en la tabla `provisioning_operations`.
2. El flujo n8n `04_error_retry_workflow.json` detecta el fallo y aplica una política de **Backoff Exponencial**:
   - **Reintento 1:** Espera 30 segundos.
   - **Reintento 2:** Espera 60 segundos.
   - **Reintento 3:** Espera 120 segundos.
3. Si tras 3 reintentos el fallo persiste, el flujo escala una alerta crítica a `#security-alerts` e inserta una incidencia técnica para remediación manual por el Administrador IAM.
4. El administrador puede inspeccionar la traza de error en **Bitácora de Auditoría** y forzar un reintento manual mediante el endpoint:
   `POST /api/v1/provisioning/retry/{operation_id}`

---

## 5. Mantenimiento de la Base de Datos PostgreSQL

- **Respaldos Periódicos:**
  ```bash
  docker exec -t jml_postgres pg_dump -U jml_admin jmldb > backup_jml_$(date +%Y%m%d).sql
  ```
- **Limpieza de Sesiones Expiradas:**
  La API ejecuta de manera programada la depuración de tokens con `expires_at < NOW()`. Para forzarlo manualmente:
  ```sql
  DELETE FROM user_sessions WHERE expires_at < NOW() AND is_active = FALSE;
  ```

