# Manual del Usuario — JML Security Automation Platform

Este manual guía a los operadores cotidianos de la plataforma en la realización de tareas operativas de Recursos Humanos, Operaciones de TI y Aprobaciones bajo el marco de **CASO 14: Joiner–Mover–Leaver**.

---

## 1. Acceso a la Plataforma e Inicio de Sesión

1. Abra su navegador web e ingrese a la URL de la plataforma (por defecto `http://localhost:3000` o `http://localhost:5173`).
2. En la pantalla de bienvenida, ingrese sus credenciales corporativas:
   - **Usuario / Correo:** Su nombre de usuario institucional asignado.
   - **Contraseña:** Su clave de acceso personal.
3. El sistema verificará su identidad y emitirá un token criptográfico seguro de sesión con expiración automática.

---

## 2. Gestión de Colaboradores (Módulo RR. HH.)

### 2.1 Consulta del Padrón de Colaboradores
1. En la barra lateral izquierda, seleccione **Colaboradores**.
2. Podrá visualizar la lista completa de empleados con sus respectivos estados:
   - `ACTIVE`: Colaborador en funciones regulares.
   - `PENDING`: Alta programada a la espera de fecha efectiva.
   - `SUSPENDED`: Suspensión temporal de accesos.
   - `TERMINATED`: Colaborador desvinculado con cuentas suspendidas y preservadas.
3. Utilice la barra de búsqueda superior para filtrar por nombre, código de colaborador (`EMP-XXXXX`) o correo institucional.

### 2.2 Registro de un Nuevo Colaborador
1. Haga clic en el botón **+ Nuevo Colaborador** en la esquina superior derecha.
2. Complete los datos obligatorios del formulario:
   - **Código de Colaborador:** Identificador único institucional (ej. `EMP-00150`).
   - **Nombres y Apellidos:** Nombre completo.
   - **Correo Corporativo:** Correo a aprovisionar (ej. `maria.lopez@empresa.com`).
   - **Departamento:** Área de adscripción (ej. `Ingeniería`, `Finanzas`).
   - **Cargo Laboral:** Rol funcional asignado.
   - **Fecha de Ingreso:** Fecha efectiva pactada en el contrato.
3. Presione **Guardar Colaborador**.

---

## 3. Disparo y Consulta de Eventos JML

### 3.1 Registrar un Evento JOINER (Alta)
1. Diríjase a la sección **Eventos JML** en el menú lateral.
2. Haga clic en **+ Registrar Evento JML**.
3. Seleccione el tipo de evento: **JOINER (Alta)**.
4. Indique el colaborador correspondiente y la **Fecha Efectiva**.
   - *Nota de Seguridad:* Si la fecha efectiva es futura, el sistema pondrá el evento en estado programado para evitar la habilitación prematura de accesos.
5. Presione **Crear Evento**. El evento será procesado por el motor de aprovisionamiento o enviado a aprobación si requiere privilegios elevados.

### 3.2 Registrar un Evento MOVER (Cambio de Cargo)
1. En **Eventos JML**, seleccione **+ Registrar Evento JML** y elija **MOVER (Cambio)**.
2. Seleccione al colaborador y especifique el nuevo departamento y cargo.
3. El sistema calculará automáticamente la diferencia de privilegios:
   - Los grupos y permisos del cargo anterior serán retirados formalmente.
   - Los accesos requeridos para el nuevo cargo serán asignados sin riesgo de acumulación injustificada de privilegios (*Privilege Creep*).

### 3.3 Registrar un Evento LEAVER (Baja)
1. En **Eventos JML**, seleccione **+ Registrar Evento JML** y elija **LEAVER (Baja)**.
2. Ingrese la fecha de terminación laboral y confirme la solicitud.
3. El motor ejecutará el flujo de offboarding:
   - Revocación inmediata de todas las sesiones web y tokens OAuth/OIDC.
   - Deshabilitación de cuentas en Microsoft Entra ID, Active Directory y Google Workspace.
   - Preservación no destructiva de los correos y archivos para fines legales.

---

## 4. Bandeja de Aprobaciones (Gobernanza y SoD)

Los usuarios con rol de **Aprobador** o **Gerente** deben revisar las solicitudes de acceso con privilegios especiales:
1. Ingrese a la sección **Aprobaciones** del menú lateral.
2. Podrá ver la lista de requerimientos pendientes (`PENDING`).
3. Para cada solicitud:
   - Revise el título, justificación empresarial y colaborador afectado.
   - Haga clic en **Aprobar** para autorizar el aprovisionamiento inmediato.
   - O haga clic en **Rechazar** especificando la causa del rechazo.
4. *Restricción SoD:* El sistema no le permitirá aprobar solicitudes creadas por usted mismo.

---

## 5. Descarga de Reportes Oficiales

1. Ingrese a la sección **Reportes**.
2. Seleccione el tipo de informe que requiere:
   - **Reporte Ejecutivo de Gestión JML:** Resumen de altas, bajas, tiempos medios y ahorro operativo estimado.
   - **Reporte de Auditoría ISO/IEC 27001 (A.5.16 / A.5.18):** Evidencias detalladas de controles y revocación de accesos.
   - **Reporte de Reconciliación IAM:** Cuentas huérfanas y zombis detectadas.
3. Elija el formato deseado: **PDF**, **Word (.docx)** o **Excel (.xlsx)**.
4. Haga clic en **Descargar Reporte** para obtener el archivo generado en tiempo real.

