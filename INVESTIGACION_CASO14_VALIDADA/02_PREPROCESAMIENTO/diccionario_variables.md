# Diccionario de Variables del Dataset Experimental JML

**Benchmark Base**: IBM HR Analytics Employee Attrition & Performance Dataset  
**Hash SHA-256 de Entrada**: `a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659`  
**Total de Casos Evaluados**: 100 (40 JOINER, 30 MOVER, 30 LEAVER)  

| Variable | Tipo de Dato | Clasificación | Valores / Rango | Descripción Metodológica |
| :--- | :--- | :--- | :--- | :--- |
| `record_id` | Integer | Identificador | Continuo / Específico | Índice correlativo secuencial del experimento (1 a 100). |
| `experimental_scenario_id` | String | Identificador | Continuo / Específico | Código unívoco del escenario de prueba (SCEN-JOINER-xxx). |
| `event_type` | Categorical | Diseño Experimental | JOINER, MOVER, LEAVER | Fase del ciclo de vida IAM evaluada. |
| `is_simulated_scenario` | Boolean | Metodología | Continuo / Específico | Declara expresamente si el evento es un escenario experimental simulado. |
| `effective_date` | Date (ISO 8601) | Diseño Experimental | Continuo / Específico | Fecha efectiva de aplicación de la directiva de provisión. |
| `employee_number` | String | Identidad Pseudonimizada | Continuo / Específico | Identificador corporativo normalizado (EMP-IBM-xxxx). |
| `first_name` | String | Identidad Pseudonimizada | Continuo / Específico | Nombre de pila asignado determinísticamente. |
| `last_name` | String | Identidad Pseudonimizada | Continuo / Específico | Apellido asignado determinísticamente. |
| `email` | String (RFC 5322) | Identidad Pseudonimizada | Continuo / Específico | Cuenta de correo corporativo para aprovisionamiento IAM. |
| `national_id` | String | Identidad Pseudonimizada | Continuo / Específico | Documento nacional de identidad generado para la prueba. |
| `current_department` | String | Catálogo JML | Continuo / Específico | Departamento funcional actual del colaborador. |
| `current_position` | String | Catálogo JML | Continuo / Específico | Cargo actual con matriz de entitlements asociada. |
| `target_department` | String | Catálogo JML (Mover) | Continuo / Específico | Departamento destino para eventos MOVER. |
| `target_position` | String | Catálogo JML (Mover) | Continuo / Específico | Puesto objetivo para el cálculo diferencial de permisos. |
| `original_employee_number` | Integer | Dato Original Auténtico | Continuo / Específico | EmployeeNumber original del dataset IBM HR. |
| `original_age` | Integer | Dato Original Auténtico | Continuo / Específico | Edad empírica registrada en IBM HR. |
| `original_gender` | String | Dato Original Auténtico | Continuo / Específico | Género registrado en el benchmark IBM. |
| `original_department` | String | Dato Original Auténtico | Continuo / Específico | Departamento original registrado por IBM Watson. |
| `original_job_role` | String | Dato Original Auténtico | Continuo / Específico | Cargo original en el dataset público IBM HR. |
| `original_attrition` | String | Dato Original Auténtico | Yes, No | Variable objetivo de atrición original en IBM HR. |
| `original_years_at_company` | Integer | Dato Original Auténtico | Continuo / Específico | Años de servicio en la organización según IBM HR. |
| `original_years_in_current_role` | Integer | Dato Original Auténtico | Continuo / Específico | Años en el puesto actual según IBM HR. |
| `original_monthly_income` | Integer (USD) | Dato Original Auténtico | Continuo / Específico | Ingreso mensual registrado en el dataset IBM. |
| `original_total_working_years` | Integer | Dato Original Auténtico | Continuo / Específico | Años acumulados de experiencia laboral total. |
| `original_education_field` | String | Dato Original Auténtico | Continuo / Específico | Área de formación académica en el benchmark IBM. |
| `original_job_satisfaction` | Integer (1-4) | Dato Original Auténtico | Continuo / Específico | Nivel de satisfacción laboral (escala Likert). |
| `original_environment_satisfaction` | Integer (1-4) | Dato Original Auténtico | Continuo / Específico | Satisfacción con el entorno de trabajo (Likert). |
