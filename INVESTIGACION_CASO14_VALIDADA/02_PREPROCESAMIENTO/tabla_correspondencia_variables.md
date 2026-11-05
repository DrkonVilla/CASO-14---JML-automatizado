# Tabla de Correspondencia: Variables Originales IBM HR vs. Entorno JML

Esta tabla documenta la trazabilidad estricta entre las variables originales del benchmark público de IBM Watson y los atributos utilizados en la plataforma de automatización JML.

| Variable Original IBM HR | Tipo Original | Variable Homologada JML | Tipo JML | Transformación Aplicada | Propósito en la Investigación |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `EmployeeNumber` | Entero (1..2068) | `original_employee_number` / `employee_number` | Entero / `EMP-IBM-xxxx` | Preservado como clave foránea; prefijado con código corporativo. | Identificación unívoca del colaborador y trazabilidad. |
| `Department` | Categórica (3 áreas) | `original_department` / `current_department` | String / Catálogo JML | Mapeo determinista al catálogo de 5 áreas corporativas. | Selección de políticas de aprovisionamiento de grupo. |
| `JobRole` | Categórica (9 roles) | `original_job_role` / `current_position` | String / Catálogo JML | Homologación con puestos RBAC (`DEV-SR`, `SEC-ANALYST`, etc.). | Activación de políticas de privilegios en sistemas conectados. |
| `Attrition` | Booleana (`Yes`/`No`) | `original_attrition` / `event_type` | String / Enum JML | Los 30 LEAVER corresponden directamente a registros con `Attrition == 'Yes'`. | Vinculación empírica de desvinculaciones con atrición observada. |
| `Age` | Entero (18..60) | `original_age` | Entero | Preservado sin alteración. | Caracterización demográfica de la cohorte. |
| `YearsAtCompany` | Entero (0..40) | `original_years_at_company` | Entero | Preservado sin alteración. | Modelado de antigüedad laboral. |
| `YearsInCurrentRole` | Entero (0..18) | `original_years_in_current_role` | Entero | Preservado sin alteración. | Contexto de permanencia en el puesto previo a transición. |
| `MonthlyIncome` | Entero (USD) | `original_monthly_income` | Entero | Preservado sin alteración. | Control de correlación salarial. |
| `TotalWorkingYears` | Entero | `original_total_working_years` | Entero | Preservado sin alteración. | Nivel de experiencia acumulada. |
| `JobSatisfaction` | Likert (1..4) | `original_job_satisfaction` | Entero | Preservado sin alteración. | Indicador de clima laboral reportado en benchmark. |
| *(No existe en IBM)* | — | `first_name`, `last_name` | String | Asignación determinista a partir de lista fija y `EmployeeNumber`. | Construcción de identidades legibles sin violar privacidad. |
| *(No existe en IBM)* | — | `email` | String RFC 5322 | Síntesis RFC 5322: `{nombre}.{apellido}_{id}@corp.local`. | Identificador de cuenta en Entra ID, AD y Google Workspace. |
| *(No existe en IBM)* | — | `target_department`, `target_position` | Catálogo JML | Regla de transición de puesto para MOVER (p. ej. TI -> CIBER). | Evaluación del cálculo diferencial de privilegios PoLP. |
