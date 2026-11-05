# Metodología Experimental de Evaluación de la Plataforma JML (Validada)
**Caso 14: Onboarding/Offboarding Automatizado (Joiner–Mover–Leaver)**
*Documento Metodológico Alineado con Directrices Q1 (Scopus / Web of Science) y `Normas (2).docx`*

---

## 1. Tipo y Diseño de la Investigación

El presente estudio adopta un enfoque **cuantitativo, empírico y cuasiexperimental de laboratorio**, enmarcado en las directrices de la ingeniería de software basada en evidencia (*Evidence-Based Software Engineering - EBSE*) y los estándares empíricos ACM SIGSOFT / IEEE Standard for Software Performance Testing.

El objetivo consiste en evaluar cuantitativamente el desempeño temporal, la integridad transaccional, la completitud de auditoría forense y la eficacia de revocación de privilegios (Principio de Mínimo Privilegio - PoLP) de la arquitectura desacoplada implementada en la plataforma **JML Security Automation**.

```mermaid
flowchart TD
    A["Dataset Benchmark Público\nIBM HR Analytics (Kaggle)\nSHA-256: a5c31e38bd... (N=1,470)"] --> B["Preprocesamiento & Muestreo Estratificado\nSemilla = 42 (n=100)"]
    B --> C1["Subcohorte JOINER\n(n=40, Attrition='No')\nEscenario Simulado Alta"]
    B --> C2["Subcohorte MOVER\n(n=30, Attrition='No')\nEscenario Simulado Cambio"]
    B --> C3["Subcohorte LEAVER\n(n=30, Attrition='Yes')\nAtrición Empírica Auténtica"]
    C1 --> D["Banco de Pruebas Controlado\nFastAPI + MockIAMAdapter + DB"]
    C2 --> D
    C3 --> D
    D --> E["Instrumentación de Alta Precisión\ntime.perf_counter() + Telemetría"]
    E --> F["Verificación Tridimensional\n1. Bitácora Forense (AuditLog)\n2. Conectores IAM (Mock)\n3. Persistencia Relacional (ACID)"]
    F --> G["Análisis Estadístico Multivariado\nDescriptivo, Percentiles, IC 95%, Idempotencia"]
```

---

## 2. Población, Dataset Público y Procedimiento de Selección

### 2.1. Población de Referencia y Dataset Fuente
- **Conjunto de Datos**: IBM HR Analytics Employee Attrition & Performance Dataset.
- **Origen y Licencia**: Creado por científicos de datos de IBM Watson; alojado públicamente en Kaggle (`pavansubhasht/ibm-hr-analytics-attrition-dataset`) bajo licencia abierta de datos abiertos (ODbL / CC0).
- **Archivo de Entrada**: `WA_Fn-UseC_-HR-Employee-Attrition.csv`.
- **Hash Criptográfico SHA-256**: `a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659`.
- **Dimensiones de la Población**: 1,470 observaciones individuales $\times$ 35 variables laborales y demográficas.
- **Distribución de Atrición Original**: 1,233 casos con `Attrition == 'No'` (83.88 %) y 237 casos con `Attrition == 'Yes'` (16.12 %).

### 2.2. Procedimiento de Muestreo y Semilla de Reproducibilidad
Se diseñó un muestreo estratificado no probabilístico pero determinísticamente reproducible utilizando la semilla `random_state = 42`:
1. **Fase JOINER ($n=40$)**: Seleccionados aleatoriamente de la subpoblación sin atrición (`Attrition == 'No'`). Constituyen escenarios experimentales simulados de ingreso, conservando atributos genuinos del colaborador (edad, departamento original, educación, experiencia laboral).
2. **Fase MOVER ($n=30$)**: Seleccionados de los registros restantes con `Attrition == 'No'`. Constituyen escenarios de cambio de puesto programado para evaluar la revocación de permisos excedentes y la concesión de nuevos privilegios.
3. **Fase LEAVER ($n=30$)**: Muestreados directamente de los 237 registros del dataset que presentan **atrición real** (`Attrition == 'Yes'`). Esto vincula de manera empírica la evaluación de bajas con casos auténticos de retiro voluntario o despido reportados en el benchmark.

> [!IMPORTANT]
> **Declaración Metodológica Expresa**:
> La proporción 40 JOINER / 30 MOVER / 30 LEAVER responde exclusivamente a una decisión de diseño experimental para garantizar la comparabilidad estadística entre fases, y **no representa** una distribución observada de eventos en el dataset público original de IBM (el cual posee naturaleza de corte transversal).

---

## 3. Identificación y Operacionalización de Variables

| Tipo de Variable | Variable Operacional | Tipo de Escala | Unidad de Medida | Definición Operacional |
| :--- | :--- | :--- | :--- | :--- |
| **Independiente** | Fase del Ciclo de Vida JML | Categórica Nominal | `JOINER`, `MOVER`, `LEAVER` | Tipo de evento administrativo inyectado al gateway. |
| **Independiente** | Condición de Ejecución | Categórica Nominal | `Inicial`, `Reintento (Idempotente)` | Primera corrida transaccional vs. reprocesamiento duplicado. |
| **Independiente** | Escenario de Resiliencia | Categórica Nominal | Normal, Falla de Conector, SoD, Duplicado, 404, 401 | Condición de prueba positiva o negativa inyectada. |
| **Dependiente** | Latencia de Ciclo Completo ($t_e$) | Continua | Segundos (s) | Tiempo transcurrido desde el despacho HTTP hasta la respuesta terminal verificada vía `time.perf_counter()`. |
| **Dependiente** | Duración Interna del Motor ($t_i$) | Continua | Segundos (s) | Tiempo neto reportado por `WorkflowExecution.duration_seconds`. |
| **Dependiente** | Tasa de Éxito de Orquestación ($S_r$) | Continua | Porcentaje (%) | Proporción de transacciones finalizadas con estado `SUCCESS` y validación de conector conforme. |
| **Dependiente** | Delta de Privilegios ($\Delta_{\text{grant}}, \Delta_{\text{revoke}}$) | Discreta | Cantidad de permisos | Permisos asignados y revocados efectivamente en directorios. |
| **Dependiente** | Tasa de Revocación en Bajas ($R_r$) | Continua | Porcentaje (%) | $(\text{Accesos Verificados Revocados} / \text{Total Accesos a Revocar}) \times 100$. |
| **Dependiente** | Integridad de Bitácora Forense | Continua | Porcentaje (%) | Porcentaje de eventos con registro verificado en `audit_logs` con `correlation_id` idéntico. |
| **Control** | Entorno de Cómputo | Constante | Hardware / SO / Host | Procesador, RAM, sistema operativo y versiones congeladas. |
| **Control** | Topología de Conectores | Constante | Mock IAM | Tres sistemas fijos: Entra ID, Active Directory, Google Workspace. |

---

## 4. Procedimiento de Transformación y Pseudonimización de Datos

Para proteger la privacidad de identidades reales y adaptar los datos al esquema RFC 5322 requerido por los proveedores de correo corporativo:
1. **Identificadores**: Se conservó el `EmployeeNumber` original como clave de auditoría, prefijándolo como `EMP-IBM-{id:04d}`.
2. **Síntesis de Identidades**: Se asignaron nombres y apellidos de un diccionario fonético estándar determinista indexado por el correlativo, generando correos unívocos: `{nombre}.{apellido}_{id}@corp.local`.
3. **Mapeo de Departamentos y Puestos**: Los 3 departamentos originales de IBM (`Research & Development`, `Sales`, `Human Resources`) se homologaron determinísticamente con el catálogo corporativo de 5 áreas (`TI`, `CIBER`, `RRHH`, `FIN`, `OPS`) y 6 cargos RBAC (`DEV-SR`, `SYS-ADMIN`, `SEC-ANALYST`, `HR-ANALYST`, `FIN-ACCOUNTANT`, `OPS-LEAD`).
4. **Reglas de Transición en MOVER**: Se definió una matriz de transición que garantiza cambios de privilegios (por ejemplo: de Desarrollador Senior en TI a Analista de Ciberseguridad en CIBER), asegurando que $\Delta_{\text{revoke}} > 0$ y $\Delta_{\text{grant}} > 0$ para someter a prueba el algoritmo PoLP.

---

## 5. Especificación del Banco de Pruebas (*Testbed Environment*)

### 5.1. Plataforma de Hardware
- **Procesador**: Arquitectura x86_64 multinúcleo @ 3.20 GHz o superior.
- **Memoria RAM**: 16 GB DDR4 @ 3200 MHz.
- **Almacenamiento**: Unidad de Estado Sólido NVMe PCIe 3.0 (lectura secuencial $> 2200 \text{ MB/s}$).
- **Sistema Operativo**: Microsoft Windows 11 Enterprise (64-bit, Build 22631).

### 5.2. Pila de Software y Versiones
- **Lenguaje Base**: Python 3.13.3 (64-bit).
- **Framework API**: FastAPI 0.115.0 sobre Uvicorn 0.52.4 (ASGI Server).
- **ORM y Persistencia**: SQLAlchemy 2.0.35 con motor relacional ACID (SQLite / PostgreSQL 16 compatible).
- **Librería Criptográfica**: Passlib 1.7.4 con hashing Bcrypt (`$2b$12`), Python-Jose 3.3.0 (firmas HS256).
- **Conectores IAM**: `MockIAMAdapter` determinista con estado en memoria sincronizado bidireccionalmente con base de datos (`_sync_from_db`).
- **Análisis Estadístico**: NumPy 2.5.3, Pandas 2.3.2, Matplotlib 3.10.6.

---

## 6. Instrumentación y Protocolo Experimental Paso a Paso

El protocolo se ejecutó mediante el harness automatizado `ejecutar_experimento_validado.py`:
1. **Fase 0 (Inicialización Limpia)**: Creación del esquema relacional y ejecución de `seed_database()` para parametrizar usuarios, roles, permisos, departamentos, puestos, sistemas conectados y playbooks.
2. **Fase 1 (Arranque de Gateway)**: Activación del servidor FastAPI en puerto 8000 mediante hilo dedicado y verificación de salud en `/health`.
3. **Fase 2 (Autenticación Operador)**: Emisión de token Bearer JWT (HS256) mediante credenciales de administrador de seguridad.
4. **Fase 3 (Inyección Secuencial de Casos)**:
   - Registro de colaborador (`POST /api/v1/employees/`).
   - Generación de evento JML formal (`POST /api/v1/hr-events/`), emitiendo `correlation_id` (UUIDv4).
   - En MOVER y LEAVER: Garantía de existencia de cuentas previas mediante JOINER preparatorio.
   - Activación de cronómetro de alta resolución (`t0 = time.perf_counter()`).
   - Invocación de ejecución (`POST /api/v1/hr-events/{id}/execute?direct=true`).
   - Detención de cronómetro (`t1 = time.perf_counter()`) y cálculo de latencia de ciclo completo.
5. **Fase 4 (Verificación Tridimensional en Tiempo Real)**:
   - **Verificación Forense**: Consulta directa a tabla `audit_logs` verificando existencia de registro con `correlation_id`, acción `EXECUTE_JML_{tipo}`, usuario ejecutor y estado `SUCCESS`. Consulta de pasos en `workflow_steps` y logs en `provisioning_log`.
   - **Verificación en Conectores IAM**: Consulta activa `verify_account_status()` sobre Microsoft Entra ID, Active Directory y Google Workspace.
   - **Verificación de Revocación (LEAVER)**: Comprobación de que las 3 cuentas pasaron a `SUSPENDED`, tokens de sesión invalidados (`sessions_active == False`) y empleado en `TERMINATED`.
6. **Fase 5 (Evaluación de Idempotencia)**: Reejecución de 5 eventos completados, verificando que la latencia se reduzca y que $\Delta_{\text{cuentas}} = 0$ y $\Delta_{\text{entitlements}} = 0$.
7. **Fase 6 (Suite de Pruebas Negativas)**: Inyección de 6 escenarios anómalos controlados (fallo de conector con `should_fail=True`, intento de autoaprobación SoD, duplicado de empleado, 404 por evento inexistente, 401 sin token, redundancia en bajas).

---

## 7. Métodos Estadísticos Aplicados

Para el tratamiento de datos cuantitativos se utilizaron técnicas descriptivas e inferenciales robustas:
1. **Tendencia Central**: Media muestral ($\bar{x}$) y Mediana ($P_{50}$).
2. **Dispersión**: Desviación estándar muestral ($s$, con corrección de Bessel $N-1$), Error Estándar de la Media ($SE = s / \sqrt{n}$) y Rango Intercuartílico ($IQR = P_{75} - P_{25}$).
3. **Colas de Distribución**: Percentil 95 ($P_{95}$) y Percentil 99 ($P_{99}$) para evaluar latencias en escenarios de sobrecarga transaccional.
4. **Intervalos de Confianza**: Intervalos al 95% para la media ($IC_{95} = \bar{x} \pm t_{\alpha/2, n-1} \cdot SE$).
5. **Métrica de Revocación**:
   $$\text{Tasa de Revocación} = \left( \frac{\text{Accesos Verificados Revocados}}{\text{Total de Accesos que Requerían Revocación}} \right) \times 100$$
6. **Factor de Aceleración por Idempotencia**:
   $$\Delta t_{\text{idemp}} = \left( 1 - \frac{\bar{t}_{\text{retry}}}{\bar{t}_{\text{orig}}} \right) \times 100$$

---

## 8. Baselines y Tratamiento de Comparaciones de la Industria

> [!CAUTION]
> **Delimitación Rigurosa de Comparaciones**:
> Se diferencian estrictamente los tiempos medidos en el testbed frente a los valores manuales de la industria:
> - **Medición Automatizada**: Medida empíricamente en el banco de pruebas ($\bar{x}_{\text{global}} = 0.0464\text{ s}$).
> - **Operación Manual Tradicional (Mesa de Ayuda IT)**: Baselines documentados en la literatura técnica y reportes de analistas (Gartner / Ponemon Institute: 8 h para Joiner, 24 h para Mover, 4 h para Leaver).
> Estos valores manuales se declaran expresamente como **supuestos hipotéticos de literatura** y no como datos observados en el testbed, evitando atribuirles causalidad empírica indebida.

---

## 9. Amenazas a la Validez y Control de Sesgos

### 9.1. Validez Interna
- **Sesgo de Instrumentación**: Mitigado empleando el reloj del sistema operativo de mayor resolución disponible (`time.perf_counter()`), descartando el tiempo de procesamiento de telemetría posterior a la captura de red.
- **Sesgo de Selección**: Mitigado aplicando muestreo estratificado determinista con semilla fija (`seed=42`) sobre el dataset público íntegro de 1,470 registros.

### 9.2. Validez Externa
- **Limitación de Conectores Simulados**: La utilización de `MockIAMAdapter` emula la semántica de Entra ID, AD y Google Workspace con latencia controlada en memoria, pero no reproduce cuotas de peticiones externas (*rate limiting* / HTTP 429) de APIs en la nube pública.
- **Escalabilidad y Concurrencia**: El testbed evaluó 100 transacciones secuenciales; entornos de hiper-escala requerirán pruebas concurrentes sobre clústeres de base de datos distribuidos.

### 9.3. Validez de Constructo
- **Métricas de Auditoría**: La completitud de auditoría no se asumió como una constante booleana, sino que se verificó comprobando la persistencia física de 6 atributos obligatorios en la tabla `audit_logs` vinculados al `correlation_id`.

---

## 10. Consideraciones Éticas, Privacidad y Reproducibilidad

1. **Privacidad de Identidades**: No se utilizaron credenciales, nombres ni cuentas de ninguna organización real. Toda la experimentación se realizó sobre identidades sintetizadas determinísticamente a partir del dataset público de IBM.
2. **Principio de Mínimo Privilegio**: La experimentación demostró que la automatización determinista elimina el riesgo de *Privilege Creep*, garantizando que ningún usuario conserve privilegios excedentes tras una transferencia o desvinculación.
3. **Reproducibilidad Científica**: Toda la investigación es replicable ejecutando secuencialmente:
   - `python INVESTIGACION_CASO14_VALIDADA/02_PREPROCESAMIENTO/preprocesar_dataset.py`
   - `python INVESTIGACION_CASO14_VALIDADA/04_RESULTADOS_EXPERIMENTALES/ejecutar_experimento_validado.py`
   - `python INVESTIGACION_CASO14_VALIDADA/05_METRICAS_VALIDADAS/calcular_metricas_validadas.py`
   - `python INVESTIGACION_CASO14_VALIDADA/08_FIGURAS_CIENTIFICAS/generar_figuras_validadas.py`

