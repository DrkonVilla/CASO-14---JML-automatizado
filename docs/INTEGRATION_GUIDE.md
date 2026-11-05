# Guía de Integración con Proveedores de Identidad (IAM)

Esta guía detalla los pasos de configuración técnica requeridos para enlazar la plataforma **JML Security Automation Platform** con los tres entornos corporativos de identidad soportados: **Microsoft Entra ID (Azure AD)**, **Active Directory On-Premises (LDAPS)** y **Google Workspace**.

---

## 1. Integración con Microsoft Entra ID (Azure AD) & Microsoft 365

La plataforma se comunica con Entra ID a través de la API REST oficial **Microsoft Graph** utilizando el flujo de credenciales de cliente OAuth 2.0 (*Client Credentials Flow*).

### 1.1 Registro de la Aplicación en Azure Portal
1. Inicie sesión en [Azure Portal](https://portal.azure.com/) como Administrador Global o Administrador de Aplicaciones en la Nube.
2. Navegue a **Microsoft Entra ID** > **App registrations** > **New registration**.
3. Ingrese los datos:
   - **Name:** `JML-Security-Automation-Connector`
   - **Supported account types:** `Accounts in this organizational directory only (Single tenant)`
4. Haga clic en **Register**.
5. Copie el **Directory (tenant) ID** y el **Application (client) ID**.

### 1.2 Creación de Secretos de Cliente
1. Dentro del registro de la aplicación, seleccione **Certificates & secrets** > **Client secrets** > **New client secret**.
2. Asigne una descripción (ej. `JML Backend Key 2026`) y un periodo de vigencia (ej. 12 o 24 meses).
3. Copie de inmediato el **Value** del secreto generado (este valor solo se muestra una vez).

### 1.3 Asignación de Permisos de Aplicación de Microsoft Graph
1. En el menú de la aplicación, vaya a **API permissions** > **Add a permission** > **Microsoft Graph** > **Application permissions**.
2. Conceda los siguientes permisos mínimos indispensables:
   - `User.ReadWrite.All`: Para crear, suspender y actualizar cuentas de colaboradores.
   - `Directory.ReadWrite.All`: Para asignar y revocar grupos de seguridad y unidades organizativas.
   - `User.RevokeSessions.All`: Para revocar inmediatamente los tokens de refresco en procesos de baja (Leaver).
   - `Organization.Read.All`: Para monitorizar la salud del tenant y validar la conexión.
3. Haga clic en el botón **Grant admin consent for [Su Organización]** para aprobar los permisos a nivel de tenant.

### 1.4 Configuración de Variables en `.env`
```env
AZURE_TENANT_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
AZURE_CLIENT_ID=yyyyyyyy-yyyy-yyyy-yyyy-yyyyyyyyyyyy
AZURE_CLIENT_SECRET=zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz
```

---

## 2. Integración con Active Directory On-Premises (LDAPS Seguro)

Para interactuar con controladores de dominio Active Directory de forma segura, la plataforma exige el uso del protocolo **LDAPS sobre TLS en el puerto 636**.

### 2.1 Requisitos Previos en el Dominio
1. Disponer de una Autoridad de Certificación (CA) de Active Directory Certificate Services (AD CS) que haya emitido un certificado válido de servidor al Controlador de Dominio (Domain Controller).
2. Crear una cuenta de servicio dedicada en el dominio:
   - **Nombre de cuenta:** `svc-jml-connector`
   - **Ubicación:** `OU=ServiceAccounts,DC=empresa,DC=local`
   - **Contraseña:** Compleja, de al menos 24 caracteres con expiración controlada.
3. Delegar a la cuenta de servicio los privilegios estrictamente necesarios sobre la OU de colaboradores (`OU=Colaboradores,DC=empresa,DC=local`):
   - Crear y eliminar objetos de usuario.
   - Restablecer contraseñas y forzar cambio en el siguiente inicio.
   - Modificar las membresías de los grupos departamentales autorizados.

### 2.2 Configuración de Variables en `.env`
```env
AD_SERVER=ldaps://dc01.empresa.local:636
AD_BIND_DN=CN=svc-jml-connector,OU=ServiceAccounts,DC=empresa,DC=local
AD_BIND_PASSWORD=SuperSecureServicePassword123!
AD_BASE_DN=DC=empresa,DC=local
AD_USE_SSL=true
```

---

## 3. Integración con Google Workspace (Google Cloud Service Account)

La plataforma interactúa con Google Workspace a través de la API **Google Admin SDK Directory API** con delegación de autoridad en todo el dominio (*Domain-Wide Delegation*).

### 3.1 Creación de Proyecto y Cuenta de Servicio en Google Cloud
1. Inicie sesión en [Google Cloud Console](https://console.cloud.google.com/).
2. Cree un nuevo proyecto: `jml-identity-automation`.
3. Navegue a **APIs & Services** > **Library** y habilite **Admin SDK API**.
4. Vaya a **IAM & Admin** > **Service Accounts** > **Create Service Account**.
   - **Service account name:** `jml-directory-sync`
5. Haga clic en **Done**. En la cuenta creada, seleccione **Keys** > **Add Key** > **Create new key** > **JSON**. Descargue el archivo de clave privada en un lugar seguro (ej. `secrets/google_service_account.json`).
6. En la pestaña de detalles de la cuenta de servicio, copie el **OAuth 2 Client ID** (un número de 21 dígitos).

### 3.2 Habilitación de Delegación en Google Workspace Admin Console
1. Inicie sesión en [Google Admin Console](https://admin.google.com/) como Superadministrador.
2. Vaya a **Security** > **Access and data control** > **API controls** > **Manage Domain Wide Delegation**.
3. Presione **Add new** e ingrese:
   - **Client ID:** El Client ID de 21 dígitos de la cuenta de servicio de Google Cloud.
   - **OAuth scopes:**
     `https://www.googleapis.com/auth/admin.directory.user`,
     `https://www.googleapis.com/auth/admin.directory.group`
4. Presione **Authorize**.

### 3.3 Configuración de Variables en `.env`
```env
GOOGLE_WORKSPACE_CUSTOMER_ID=C01234567
GOOGLE_SERVICE_ACCOUNT_KEY_PATH=/app/secrets/google_service_account.json
GOOGLE_ADMIN_EMAIL=admin-sistema@empresa.com
```

---

## 4. Modo Simulador Stateful IAM (Aislamiento y Pruebas)

Para entornos locales de desarrollo, sandboxes y demostraciones donde no se cuenta con acceso a tenants reales de Azure, dominios AD o dominios de Google Workspace:
1. Active la variable:
   ```env
   IAM_SIMULATOR_MODE=true
   ```
2. Al estar en modo simulador, la plataforma utiliza el módulo `backend/app/integrations/mock_adapter.py`, el cual simula con fidelidad completa en memoria:
   - Creación de buzones y licencias M365 (`Mock Entra ID`).
   - Generación de atributos LDAP y ObjectGUIDs (`Mock Active Directory`).
   - Asignación de identidades Google (`Mock Google Workspace`).
   - Revocación de tokens y deltas de grupos en eventos Mover y Leaver.

