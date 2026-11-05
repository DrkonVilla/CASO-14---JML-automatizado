# Tablas Científicas de Resultados Experimentales Validados
**Plataforma JML Security Automation (Caso 14) – Estudio Empírico Orientado a Q1**

---

### Tabla 1: Características del Dataset Público y Composición de los Escenarios JML

| Parámetro Metodológico | Descripción / Valor Observado | Justificación Científica |
| :--- | :--- | :--- |
| **Nombre del Dataset Público** | IBM HR Analytics Employee Attrition & Performance Dataset | Benchmark estándar de analítica de recursos humanos (IBM Watson Open Data). |
| **Repositorio Primario** | Kaggle (`pavansubhasht/ibm-hr-analytics-attrition-dataset`) | Acceso público abierto y verificable para reproducibilidad. |
| **Hash SHA-256 del Archivo Fuente** | `a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659` | Garantía de integridad criptográfica del archivo de entrada (`WA_Fn-UseC_-HR-Employee-Attrition.csv`). |
| **Población Total del Benchmark** | 1,470 observaciones $\times$ 35 variables | Archivo original íntegro sin filtrado previo. |
| **Distribución de Atrición en Población** | `Attrition == 'No'`: 1,233 (83.88 %) \| `Attrition == 'Yes'`: 237 (16.12 %) | Distribución empírica observada en el benchmark de IBM Watson. |
| **Tamaño Muestral Seleccionado ($N$)** | **100 colaboradores** ($n_{\text{joiner}}=40$, $n_{\text{mover}}=30$, $n_{\text{leaver}}=30$) | Muestreo estratificado reproducible con semilla fijada (`random_state=42`). |
| **Subcohorte JOINER ($n=40$)** | 40 registros seleccionados de `Attrition == 'No'` | Escenarios experimentales simulados de incorporación inicial con datos auténticos de edad, área y rol. |
| **Subcohorte MOVER ($n=30$)** | 30 registros seleccionados de `Attrition == 'No'` | Escenarios simulados de cambio de puesto y área aplicando matriz de transición de permisos. |
| **Subcohorte LEAVER ($n=30$)** | 30 registros extraídos de `Attrition == 'Yes'` auténtico | Vinculación empírica directa de eventos de baja con casos reales de atrición reportados en IBM HR. |
| **Variables Originales Conservadas** | `EmployeeNumber`, `Age`, `Gender`, `Department`, `JobRole`, `Attrition`, `YearsAtCompany`, `YearsInCurrentRole`, `MonthlyIncome`, `TotalWorkingYears`, `EducationField`, `JobSatisfaction` | Datos auténticos no sintéticos extraídos directamente del archivo fuente. |
| **Variables Pseudonimizadas / Derivadas** | `first_name`, `last_name`, `email` (RFC 5322), `national_id` | Derivadas determinísticamente para satisfacer protocolos de red y proteger la privacidad. |
| **Declaración de Simulación** | Proporción 40/30/30 adoptada por diseño experimental | No se atribuye al dataset público un historial temporal JML inexistente en su formato original. |

*Nota: La extracción, muestreo y derivación se ejecutan mediante el script reproducible `preprocesar_dataset.py`.*

---

### Tabla 2: Resultados de Ejecución por Tipo de Evento JOINER, MOVER y LEAVER

| Métrica Cuantitativa | Subcohorte JOINER | Subcohorte MOVER | Subcohorte LEAVER | Consolidado Global |
| :--- | :---: | :---: | :---: | :---: |
| **Población Evaluada ($N$)** | 40 | 30 | 30 | **100** |
| **Eventos Ejecutados con Éxito** | 40 | 30 | 30 | **100** |
| **Eventos Fallidos** | 0 | 0 | 0 | **0** |
| **Tasa de Éxito Observada ($S_r$)** | 100.0% | 100.0% | 100.0% | **100.0%** |
| **Trazabilidad de Auditoría Verificada** | 100.0% (40/40) | 100.0% (30/30) | 100.0% (30/30) | **100.0% (100/100)** |
| **Verificación Post-Aprovisionamiento (Zero Trust)** | 100.0% (40/40) | 100.0% (30/30) | 100.0% (30/30) | **100.0% (100/100)** |
| **Motor de Ejecución Efectivo** | `INTERNAL_DIRECT` | `INTERNAL_DIRECT` | `INTERNAL_DIRECT` | **`INTERNAL_DIRECT`** |
| **Promedio de Pasos Ejecutados por Ciclo** | 8.0 pasos | 5.6 pasos | 9.0 pasos | **7.6 pasos** |
| **Sistemas IAM Conectados por Evento** | 3 (Entra, AD, GW) | 3 (Entra, AD, GW) | 3 (Entra, AD, GW) | **3 sistemas** |

*Nota: Las métricas de auditoría fueron validadas individualmente mediante consultas a las tablas `audit_logs`, `workflow_executions`, `workflow_steps` y `provisioning_log` en base de datos transaccional, confirmando que cada transacción cuenta con un `correlation_id` unívoco y registro de pasos exitoso.*

---

### Tabla 3: Estadísticos Descriptivos de los Tiempos de Ejecución Medidos (Segundos)

| Dimensión Estadística | JOINER ($n=40$) | MOVER ($n=30$) | LEAVER ($n=30$) | Global ($N=100$) |
| :--- | :---: | :---: | :---: | :---: |
| **Media Muestral ($\bar{x}$)** | **0.0447 s** | **0.0386 s** | **0.0563 s** | **0.0464 s** |
| **Desviación Estándar ($s$)** | 0.0034 s | 0.0029 s | 0.0769 s | 0.0423 s |
| **Error Estándar de la Media ($SE$)** | 0.0005 s | 0.0005 s | 0.0140 s | 0.0042 s |
| **Tiempo Mínimo Observado ($t_{\min}$)** | 0.0401 s | 0.0331 s | 0.0362 s | 0.0331 s |
| **Tiempo Máximo Observado ($t_{\max}$)** | 0.0598 s | 0.0475 s | 0.4566 s | 0.4566 s |
| **Mediana / Percentil 50 ($P_{50}$)** | **0.0440 s** | **0.0383 s** | **0.0401 s** | **0.0415 s** |
| **Primer Cuartil ($P_{25}$)** | 0.0425 s | 0.0365 s | 0.0384 s | 0.0388 s |
| **Tercer Cuartil ($P_{75}$)** | 0.0459 s | 0.0395 s | 0.0433 s | 0.0448 s |
| **Rango Intercuartílico ($IQR$)** | 0.0034 s | 0.0030 s | 0.0049 s | 0.0060 s |
| **Percentil 95 ($P_{95}$)** | 0.0495 s | 0.0427 s | 0.0839 s | 0.0484 s |
| **Percentil 99 ($P_{99}$)** | 0.0563 s | 0.0461 s | 0.3581 s | 0.1205 s |
| **Intervalo de Confianza 95% ($IC_{95}$)** | [0.0436, 0.0457] s | [0.0376, 0.0397] s | [0.0288, 0.0839] s | [0.0381, 0.0547] s |

*Nota: Tiempos capturados con reloj de precisión de microsegundos (`time.perf_counter()`) midiendo el ciclo completo de la petición HTTP sobre el endpoint ASGI. En LEAVER, el valor máximo ($0.4566\text{ s}$) refleja la sincronización inicial de la tabla de sesiones y cuentas.*

---

### Tabla 4: Resultados de Asignación, Modificación y Revocación de Permisos (PoLP)

| Dimensión de Gobernanza y Control de Acceso | JOINER ($n=40$) | MOVER ($n=30$) | LEAVER ($n=30$) | Total Consolidado |
| :--- | :---: | :---: | :---: | :---: |
| **Permisos Base Asignados ($\Delta_{\text{grant}}$)** | 120 | 35 | 0 | **155** |
| **Permisos Obsoletos Revocados ($\Delta_{\text{revoke}}$)** | 0 | 42 | 0 | **42** |
| **Cuentas Corporativas Inhabilitadas** | 0 | 0 | 90 | **90** |
| **Sesiones OAuth / Refresh Tokens Invalidados** | 0 | 0 | 90 | **90** |
| **Total de Accesos que Requerían Revocación** | N/A | 42 | 180 | **222** |
| **Total de Accesos con Revocación Verificada** | N/A | 42 | 180 | **222** |
| **Tasa de Revocación Efectiva (%)** | N/A | **100.0%** | **100.0%** | **100.0%** |
| **Tasa de Cuentas Inhabilitadas (%)** | N/A | N/A | **100.0%** | **100.0%** |
| **Accesos Residuales No Autorizados Post-Proceso** | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | **0 (0.0%)** |
| **Eficacia de Remediación de *Privilege Creep*** | N/A | **100.0%** | **100.0%** | **100.0%** |

*Nota: Fórmula formal de Tasa de Revocación en LEAVER: $\text{Tasa} = (\text{Accesos Verificados Revocados} / \text{Total Accesos a Revocar}) \times 100 = (180 / 180) \times 100 = 100.0\%$. En MOVER, los 42 permisos revocados corresponden a grupos de desarrollo o auditoría que dejaron de pertenecer al nuevo perfil.*

---

### Tabla 5: Resultados de las Pruebas de Idempotencia, Fallos y Recuperación

| Identificador de Prueba | Naturaleza del Escenario Evaluado | Latencia Inicial / Esperada | Latencia Reintento / Código | Variación de Latencia ($\Delta t$) | Cuentas Duplicadas en BD | Entitlements Duplicados en BD | Resultado de Integridad |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **IDEMP-01 (Joiner)** | Reejecución evento `EMP-IBM-0560` | 0.0598 s | 0.0071 s | -88.13% | 0 | 0 | Idempotencia Verificada (200 OK) |
| **IDEMP-02 (Joiner)** | Reejecución evento `EMP-IBM-0894` | 0.0471 s | 0.0055 s | -88.32% | 0 | 0 | Idempotencia Verificada (200 OK) |
| **IDEMP-03 (Joiner)** | Reejecución evento `EMP-IBM-1355` | 0.0461 s | 0.0056 s | -87.85% | 0 | 0 | Idempotencia Verificada (200 OK) |
| **IDEMP-04 (Mover)** | Reejecución evento `EMP-IBM-1430` | 0.0418 s | 0.0051 s | -87.80% | 0 | 0 | Idempotencia Verificada (200 OK) |
| **IDEMP-05 (Mover)** | Reejecución evento `EMP-IBM-1208` | 0.0430 s | 0.0056 s | -86.98% | 0 | 0 | Idempotencia Verificada (200 OK) |
| **Promedio Idempotencia** | Muestra de 5 reintentos controlados | **0.0476 s** | **0.0058 s** | **-87.82%** | **0** | **0** | **Cero Efectos Secundarios (100%)** |
| **NEG-01 (IAM Error)** | Caída simulada de conector Microsoft Graph | HTTP 500 / Incidente | INC-CD362B42 | N/A | 0 | 0 | Incidente de seguridad generado en BD |
| **NEG-02 (SoD Error)** | Violación de Segregación de Funciones | HTTP 403 Forbidden | HTTP 403 | N/A | 0 | 0 | Autoaprobación bloqueada deterministamente |
| **NEG-03 (Conflicto)** | Intento de alta de empleado duplicado | HTTP 409 Conflict | HTTP 409 | N/A | 0 | 0 | Rechazo de duplicación de identidad |
| **NEG-04 (No Encontrado)** | Petición con HREvent ID inexistente | HTTP 404 Not Found | HTTP 404 | N/A | 0 | 0 | Control de frontera en API Gateway |
| **NEG-05 (Auth)** | Invocación sin token JWT Bearer | HTTP 401 Unauthorized | HTTP 401 | N/A | 0 | 0 | Bloqueo perimetral conforme a RBAC |
| **NEG-06 (Leaver Red.)** | Doble LEAVER sobre colaborador inactivo | HTTP 200 OK | HTTP 200 | N/A | 0 | 0 | Cuentas se mantienen suspendidas sin error |

*Nota: Ante reintentos sobre eventos con estado terminal `SUCCESS`, el motor detecta la ejecución previa y retorna el registro sin reinvocar llamadas a los adaptadores IAM, reduciendo la latencia media en un 87.82% con cero cuentas o permisos duplicados.*

---

### Tabla 6: Cobertura de Trazabilidad, Auditoría y Verificación de Estados Finales

| Cláusula de Control | Nombre y Alcance del Control | Mecanismo Técnico Implementado | Evidencia Empírica Verificada | Clasificación de Resultado | Evaluación de Conformidad |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **ISO 27001 A.5.15** | Control de Acceso (*Access Control*) | RBAC por endpoint con tokens JWT HS256 firmados y control de permisos atómicos. | Bloqueo verificado: HTTP 401 sin credenciales, HTTP 403 por falta de privilegios (NEG-02, NEG-05). | Observado | **Conforme (100%)** |
| **ISO 27001 A.5.16** | Gestión de Identidades (*Identity Lifecycle*) | Ciclo integral Joiner-Mover-Leaver con registro relacional estructurado. | 100/100 eventos procesados con persistencia íntegra de estados en SQLite/PostgreSQL. | Observado | **Conforme (100%)** |
| **ISO 27001 A.5.18** | Derechos de Acceso (*Access Rights*) | Algoritmo diferencial en transiciones MOVER y suspensión total en bajas LEAVER. | 42 permisos obsoletos revocados y 90 cuentas suspendidas con 0 accesos residuales. | Observado | **Conforme (100%)** |
| **ISO 27001 A.8.15** | Registro de Eventos (*Logging*) | Registro forense en tabla `audit_logs` con `correlation_id` unívoco y marcas temporales. | 100/100 eventos auditados y comprobados con coincidencia plena en base de datos. | Observado | **Conforme (100%)** |
| **NIST Zero Trust** | Verificación Continua (*Continuous Verification*) | Sondeo activo `verify_account_status()` antes de certificar el cierre de la solicitud. | 100/100 confirmaciones de estado en Microsoft Entra ID, AD y Google Workspace. | Observado | **Conforme (100%)** |
| **Resiliencia IAM** | Idempotencia y Prevención de Duplicados | Control relacional de ejecuciones y validación de estado previo. | 5/5 reintentos con 0 cuentas y 0 permisos duplicados; aceleración del 87.82%. | Observado | **Conforme (100%)** |
| **Baseline Industria** | Comparativa SLA Manual vs. Automatizado | Tiempos de mesa de ayuda tradicional IT basados en literatura de la industria (Gartner/Ponemon). | Manual: 4h a 24h vs. Automático: 0.038s a 0.056s. *(Baseline teórico de referencia).* | **Supuesto Hipotético** | **Referencial (No Causal)** |

*Nota: Los tiempos manuales se clasifican formalmente como supuestos hipotéticos de literatura internacional y no como mediciones realizadas en el banco de pruebas experimental.*

