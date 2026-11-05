# Documentación y Referencia del Dataset Experimental

---

## 1. Identificación del Dataset Público de Referencia

Para sustentar la evaluación experimental de la plataforma **JML Security Automation (Caso 14)** bajo criterios rigurosos de validez científica, disponibilidad pública y reproducibilidad internacional, se seleccionó el conjunto de datos de referencia corporativo de Recursos Humanos desarrollado por científicos de datos de IBM:

- **Nombre Oficial**: *IBM HR Analytics Employee Attrition & Performance Dataset*
- **Entidad Creadora**: IBM Watson Analytics Data Science Team
- **Repositorio Oficial de Acceso Público**: [Kaggle Dataset Hub - IBM HR Analytics](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)
- **Identificador Persistente / Referencia DOI**: `10.34740/KAGGLE/DS/1067`
- **Licencia de Distribución**: Open Data Commons Public Domain Dedication and License (PDDL / Open Data)
- **Área Temática**: Dinámica organizacional, rotación laboral de empleados (*Employee Attrition*), promociones y estructura de roles corporativos.

---

## 2. Características Estructurales del Dataset Original

El dataset original suministrado por IBM contiene registros de empleados en formato tabular con las siguientes dimensiones:

- **Número Total de Registros**: 1,470 colaboradores únicos.
- **Número Total de Variables**: 35 atributos cuantitativos y categóricos.
- **Naturaleza de los Datos**: Datos tabulares representativos de una organización corporativa con áreas funcionales estándar de operaciones, investigación, desarrollo y ventas.

### Variables Seleccionadas para el Estudio IAM

De las 35 variables originales, se seleccionó y procesó un subconjunto de 14 variables de alta relevancia para el modelado de políticas de control de acceso basado en roles (RBAC) y la gestión del ciclo de vida del usuario:

| Variable Original IBM | Tipo de Dato | Rol en la Plataforma JML | Justificación IAM |
| :--- | :--- | :--- | :--- |
| `EmployeeNumber` | Entero Único | Identificador del Empleado | Clave natural para trazabilidad y unicidad de cuenta corporativa. |
| `Attrition` | Categórico (`Yes`/`No`) | Estado de Retención / Baja | Determinante del evento de baja laboral (**LEAVER**). |
| `Department` | Categórico (3 niveles) | Departamento Organizacional | Define el alcance base de políticas de grupo y accesos departamentales. |
| `JobRole` | Categórico (9 niveles) | Cargo o Puesto de Trabajo | Determina la matriz de privilegios y entitlements requeridos (RBAC). |
| `JobLevel` | Entero (1 a 5) | Nivel Jerárquico | Define la necesidad de aprobaciones previas y segregación de funciones. |
| `YearsAtCompany` | Entero (0 a 40) | Antigüedad Corporativa | Diferencia ingresos recientes (**JOINER**) de personal con trayectoria (**MOVER**). |
| `YearsInCurrentRole` | Entero (0 a 18) | Tiempo en Cargo Actual | Indicador de estabilidad de rol o madurez para transición horizontal/vertical. |
| `TotalWorkingYears` | Entero (0 a 40) | Experiencia Total | Metadato para asignación de privilegios senior o acceso a entornos críticos. |
| `EducationField` | Categórico (6 niveles) | Formación Profesional | Metadato utilizado para desambiguación y creación de perfiles funcionales. |
| `Gender` | Categórico (`Male`/`Female`) | Género | Generación realista de nombres, apellidos y correos institucionales. |
| `MonthlyIncome` | Cuantitativo Continuo | Salario Mensual | Nivel de criticidad financiera para segregación de funciones (SoD). |
| `OverTime` | Categórico (`Yes`/`No`) | Horas Extraordinarias | Condición para acceso temporal fuera de horario laboral. |
| `BusinessTravel` | Categórico (3 niveles) | Nivel de Movilidad | Parámetro para políticas de acceso condicional y VPN Zero Trust. |
| `StandardHours` | Entero Constante (80) | Horas Estándar | Constante laboral eliminada durante el saneamiento. |

---

## 3. Procedimiento de Transformación y Mapeo a Eventos JML

Dado que el dataset original de IBM fue concebido para el análisis predictivo de rotación y no como una bitácora transaccional de eventos de seguridad en tiempo real, se diseñó e implementó un protocolo formal de derivación y transformación determinista (`generar_dataset.py`) para construir una cohorte experimental equilibrada de **100 casos de prueba**:

### 3.1. Reglas de Clasificación y Derivación de Eventos

1. **Subcohorte JOINER ($N = 40$, 40%)**:
   - **Criterio de Selección**: Registros de empleados con retención activa (`Attrition == "No"`) y antigüedad mínima (`YearsAtCompany == 0` o menor percentil de permanencia).
   - **Simulación del Evento**: Se modela como una contratación reciente que requiere aprovisionamiento inicial integral en Microsoft Entra ID, Active Directory y Google Workspace.
   - **Configuración Organizacional**: Departamento y puesto asignados de forma directa según su registro original.
   - **Estado Inicial**: `PENDING_JOIN` $\rightarrow$ `ACTIVE`.

2. **Subcohorte MOVER ($N = 30$, 30%)**:
   - **Criterio de Selección**: Registros de empleados con permanencia sostenida (`Attrition == "No"`) y trayectoria comprobable en la compañía (`YearsAtCompany > 2`).
   - **Simulación del Evento**: Se modela una transferencia departamental o promoción de cargo (movimiento horizontal o vertical).
   - **Regla de Transición**: El registro conserva su departamento y puesto actual como origen (`current_department`, `current_position`) y se le asigna de manera determinista un departamento y puesto destino diferente (`target_department`, `target_position`).
   - **Evaluación Clave**: Se somete al sistema al cálculo diferencial de privilegios ($\Delta_{\text{grant}}$ y $\Delta_{\text{revoke}}$) para comprobar la erradicación del *Privilege Creep*.

3. **Subcohorte LEAVER ($N = 30$, 30%)**:
   - **Criterio de Selección**: Registros de empleados con desvinculación documentada (`Attrition == "Yes"`).
   - **Simulación del Evento**: Desvinculación laboral definitiva (renuncia voluntaria o despido).
   - **Evaluación Clave**: Se somete al sistema al protocolo de revocación inmediata de cuentas, bloqueo de credenciales y remediación de accesos residuales (*zero residual access*).

### 3.2. Saneamiento y Generación de Metadatos Sintéticos

Para garantizar la interoperabilidad con las APIs del sistema y respetar el principio de protección de datos personales:
- Se generaron nombres y apellidos sintéticos coherentes basados en bancos de nombres estándar asociados al género del registro.
- Se construyó una dirección de correo institucional normalizada (`nombre.apellido@corp.local`) bajo convención corporativa estricta.
- Se generó un identificador de documento nacional unívoco (`DNI-XXXXXXX`).
- Se establecieron fechas efectivas de ejecución en formato ISO 8601 (`YYYY-MM-DD`).

---

## 4. Estructura del Dataset Procesado (`03_dataset_procesado.csv`)

El archivo final generado cuenta con las siguientes columnas y tipos de datos:

```csv
record_id,employee_number,event_type,first_name,last_name,email,national_id,current_department,current_position,target_department,target_position,years_at_company,monthly_income,effective_date
REC-001,EMP-1001,JOINER,Carlos,Mendoza,carlos.mendoza@corp.local,DNI-7001001,TI,Desarrollador Senior,TI,Desarrollador Senior,0,4500.0,2026-11-01
...
REC-041,EMP-1041,MOVER,Elena,Vega,elena.vega@corp.local,DNI-7001041,Ventas,Ejecutivo Comercial,Operaciones,Especialista de Operaciones,4,3800.0,2026-11-01
...
REC-071,EMP-1071,LEAVER,Roberto,Salas,roberto.salas@corp.local,DNI-7001071,Finanzas,Analista Contable,Finanzas,Analista Contable,3,4200.0,2026-11-01
```

---

## 5. Declaración Explícita de Limitaciones del Dataset

En estricta concordancia con la integridad científica requerida por revistas indizadas en Q1:

1. **Ausencia de Marcas Temporales de Red Nativas**: El dataset original de IBM es un archivo estático de corte transversal (*cross-sectional*). Las marcas de tiempo de llegada de las solicitudes y los retardos entre eventos fueron sintetizados siguiendo una distribución controlada.
2. **Derivación Simétrica de Transiciones MOVER**: Las transiciones de cargo para los 30 casos de Mover fueron construidas mapeando departamentos de origen hacia departamentos destino válidos del catálogo corporativo, garantizando que siempre existiera una variación no vacía en el conjunto de privilegios requeridos ($\Delta_{\text{revoke}} > 0$).
3. **Escala de la Muestra Experimental**: Se utilizó una cohorte focalizada de 100 eventos (40 Joiners, 30 Movers, 30 Leavers). Si bien esta muestra permite calcular con significancia estadística las medias, desviaciones estándar y percentiles de latencia bajo una carga secuencial controlada, no modela ráfagas masivas concurrentes de concurrencia extrema (cargas superiores a 10,000 eventos concurrentes).
4. **Entorno Simulado de Conectores**: Los eventos interactuaron con el conector de alta fidelidad `MockIAMAdapter` y la base de datos PostgreSQL, sin incurrir en cuotas reales de facturación o *rate-limiting* externo de nubes públicas como Microsoft Entra ID o Google Cloud Identity.

