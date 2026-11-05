# Documento de Procedencia, Integridad y Limitaciones del Dataset Público

## 1. Identificación y Procedencia del Dataset Original
- **Nombre Oficial**: IBM HR Analytics Employee Attrition & Performance Dataset.
- **Autor / Creador**: IBM Watson Data Scientists & Executive Advisors.
- **Repositorio Primario**: Kaggle Datasets (`pavansubhasht/ibm-hr-analytics-attrition-dataset`).
- **URL de Referencia**: https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset
- **Acceso Público Directo Verificado**: Repositorio de Investigación Abierta GitHub (raw mirror).
- **Nombre de Archivo Local**: `WA_Fn-UseC_-HR-Employee-Attrition.csv`
- **Fecha de Descarga y Verificación**: 2026-11-05
- **Licencia**: Open Database License (ODbL) / Public Domain Dedication (CC0 / IBM Watson Open Data).

---

## 2. Integridad Criptográfica y Dimensiones del Archivo de Entrada
- **Algoritmo de Hash**: SHA-256
- **Hash SHA-256 Verificado**:
  `a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659`
- **Tamaño del Archivo**: 227,977 bytes (222.6 KB)
- **Total de Observaciones (Filas)**: 1,470 colaboradores
- **Total de Variables (Columnas)**: 35 características empíricas laborales
- **Distribución de Atrición Observada en la Población**:
  - `Attrition == 'No'`: 1,233 registros (83.88 %)
  - `Attrition == 'Yes'`: 237 registros (16.12 %)
- **Departamentos Originales de IBM**:
  - `Research & Development`: 961 registros (65.37 %)
  - `Sales`: 446 registros (30.34 %)
  - `Human Resources`: 63 registros (4.29 %)

---

## 3. Estrategia y Justificación Metodológica de Muestreo

### 3.1. Justificación del Tamaño de Muestra ($N=100$)
El tamaño de muestra de $N=100$ responde a una decisión del diseño experimental orientada a evaluar la estabilidad, latencia, completitud de auditoría y comportamiento transaccional del sistema JML bajo condiciones secuenciales controladas con precisión de microsegundos.

### 3.2. Criterios de Selección y Semilla de Aleatoriedad
- **Semilla Pseudoaleatoria**: `seed = 42` (utilizada en Python `random` y `numpy` / `pandas`).
- **Composición de los Escenarios Experimentales JML**:
  1. **Subcohorte JOINER ($n=40$)**: 40 registros seleccionados de la subpoblación con `Attrition == 'No'`. Constituyen escenarios experimentales simulados de incorporación inicial a la organización, utilizando las características laborales auténticas del colaborador (edad, departamento, rol, educación, años de experiencia).
  2. **Subcohorte MOVER ($n=30$)**: 30 registros seleccionados de la subpoblación con `Attrition == 'No'`. Representan transiciones departamentales y cambios de puesto programados mediante reglas deterministas entre cargos del catálogo corporativo, con el fin de evaluar el algoritmo de cálculo diferencial de privilegios ($\Delta_{\text{grant}}$ y $\Delta_{\text{revoke}}$).
  3. **Subcohorte LEAVER ($n=30$)**: 30 registros seleccionados directamente de la subpoblación auténtica con `Attrition == 'Yes'` (237 disponibles). Este criterio vincula empíricamente los eventos de desvinculación con colaboradores que efectivamente presentaron atrición en el benchmark de IBM HR.

> [!IMPORTANT]
> **Declaración de Transparencia Científica**:
> La proporción 40 JOINER / 30 MOVER / 30 LEAVER es una decisión metodológica del diseño experimental para balancear la carga de prueba entre las tres fases del ciclo de vida IAM, y **no representa** una distribución observada de eventos en el dataset de IBM (el cual es de corte transversal y no incluye un registro longitudinal de transiciones JML en tiempo real).

---

## 4. Diferenciación entre Datos Originales y Datos Derivados

| Categoría | Variables Incluidas | Naturaleza y Tratamiento |
| :--- | :--- | :--- |
| **Variables Originales Conservadas** | `EmployeeNumber`, `Age`, `Department`, `JobRole`, `Attrition`, `YearsAtCompany`, `YearsInCurrentRole`, `MonthlyIncome`, `TotalWorkingYears`, `EducationField`, `JobSatisfaction`, `EnvironmentSatisfaction` | Procedencia directa del archivo `WA_Fn-UseC_-HR-Employee-Attrition.csv`. No se alteraron sus valores ni se generaron con fórmulas sintéticas. |
| **Variables Pseudonimizadas / Derivadas** | `first_name`, `last_name`, `email`, `national_id` | Derivadas con el único propósito de satisfacer las especificaciones RFC 5322 (formato de correo) y los esquemas de identidad de la plataforma JML, preservando la privacidad y evitando el uso de identidades corporativas reales. |
| **Variables Experimentales Simuladas** | `event_type`, `effective_date`, `target_department_id`, `target_position_id` | Construidas explícitamente para el diseño experimental. El cambio de puesto en MOVER se modela siguiendo una matriz de transición coherente con el catálogo RBAC. |

---

## 5. Limitaciones del Conjunto de Datos
1. **Corte Transversal**: El benchmark original de IBM Watson es una instantánea estática; no contiene marcas temporales de eventos de ciclo de vida ni bitácoras históricas de aprovisionamiento Active Directory o Microsoft Entra ID.
2. **Homologación de Catálogos**: Los departamentos originales de IBM (`Research & Development`, `Sales`, `Human Resources`) debieron mapearse a las áreas funcionales del catálogo corporativo (`Tecnología e Información`, `Ciberseguridad y Riesgos`, `Operaciones Comerciales`, `Recursos Humanos`, `Finanzas y Contabilidad`) para activar las políticas RBAC preconfiguradas en el sistema.
3. **Privacidad y Cumplimiento Normativo**: Al tratarse de un dataset público abierto, no se compromete ninguna información privada de colaboradores reales. Toda la experimentación se ejecuta en aislamiento sobre adaptadores IAM simulados.

