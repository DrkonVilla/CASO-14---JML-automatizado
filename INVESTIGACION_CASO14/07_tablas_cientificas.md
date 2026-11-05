# Tablas Científicas de Resultados Experimentales
**Plataforma JML Security Automation (Caso 14) – Estudio Empírico Orientado a Q1**

---

### Tabla 1: Resumen General de la Campaña Experimental y Eficacia de Orquestación

| Métrica Cuantitativa | Subcohorte JOINER | Subcohorte MOVER | Subcohorte LEAVER | Consolidado Global |
| :--- | :---: | :---: | :---: | :---: |
| **Población Evaluada ($N$)** | 40 | 30 | 30 | **100** |
| **Eventos Ejecutados con Éxito** | 40 | 30 | 30 | **100** |
| **Eventos Fallidos** | 0 | 0 | 0 | **0** |
| **Tasa de Éxito de Orquestación ($S_r$)** | 100.0% | 100.0% | 100.0% | **100.0%** |
| **Trazabilidad Forense Completa (`correlation_id`)** | 100.0% (40/40) | 100.0% (30/30) | 100.0% (30/30) | **100.0% (100/100)** |
| **Verificación Post-Aprovisionamiento Zero Trust** | 100.0% (40/40) | 100.0% (30/30) | 100.0% (30/30) | **100.0% (100/100)** |
| **Motor de Ejecución Dominante** | n8n Orchestrator | n8n Orchestrator | n8n Orchestrator | **n8n Orchestrator** |
| **Cantidad Media de Pasos por Flujo** | 8.0 pasos | 4.0 pasos | 9.0 pasos | **7.1 pasos** |

*Nota: Todas las mediciones fueron capturadas en tiempo real mediante el harness de prueba experimental sobre el entorno Docker con conectores MockIAMAdapter sincronizados bidireccionalmente con PostgreSQL.*

---

### Tabla 2: Análisis Estadístico Paramétrico y No Paramétrico de Latencias de Ejecución

| Dimensión de Latencia (s) | JOINER ($N=40$) | MOVER ($N=30$) | LEAVER ($N=30$) | Global ($N=100$) |
| :--- | :---: | :---: | :---: | :---: |
| **Media Muestral ($\bar{x}$)** | **0.3938 s** | **0.4042 s** | **0.2811 s** | **0.3631 s** |
| **Desviación Estándar ($s$)** | 0.1971 s | 0.2901 s | 0.0841 s | 0.2120 s |
| **Error Estándar de la Media ($SE$)** | 0.0312 s | 0.0530 s | 0.0154 s | 0.0212 s |
| **Tiempo Mínimo Observado ($t_{\min}$)** | 0.2084 s | 0.1971 s | 0.2035 s | 0.1971 s |
| **Tiempo Máximo Observado ($t_{\max}$)** | 1.0114 s | 1.7203 s | 0.5953 s | 1.7203 s |
| **Mediana / Percentil 50 ($P_{50}$)** | **0.3246 s** | **0.3221 s** | **0.2600 s** | **0.2897 s** |
| **Rango Intercuartílico ($IQR$)** | 0.1492 s | 0.1584 s | 0.0892 s | 0.1345 s |
| **Percentil 95 ($P_{95}$)** | 0.9542 s | 0.7580 s | 0.4422 s | 0.7101 s |
| **Percentil 99 ($P_{99}$)** | 1.0094 s | 1.4537 s | 0.5717 s | 1.0185 s |

*Nota: Tiempos registrados con precisión de microsegundos mediante `time.perf_counter()`. La fase LEAVER exhibió la menor dispersión ($s=0.0841\text{ s}$), mientras que MOVER mostró colas largas debido al cálculo diferencial matricial entre catálogos de privilegios.*

---

### Tabla 3: Dinámica Diferencial de Privilegios y Verificación del Principio de Mínimo Privilegio (PoLP)

| Parámetro de Gobernanza IAM | JOINER ($N=40$) | MOVER ($N=30$) | LEAVER ($N=30$) | Total Consolidado |
| :--- | :---: | :---: | :---: | :---: |
| **Permisos Base Concedidos ($\Delta_{\text{grant}}$)** | 123 | 7 | 0 | **130** |
| **Permisos Revocados por Transición ($\Delta_{\text{revoke}}$)** | 0 | 3 | 0 | **3** |
| **Cuentas Corporativas Inhabilitadas** | 0 | 0 | 90 | **90** |
| **Sesiones OAuth / JWT Invalidadas** | 0 | 0 | 30 | **30** |
| **Accesos Residuales No Autorizados Post-Ejecución** | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | **0 (0.0%)** |
| **Eficacia de Remediación de *Privilege Creep*** | N/A | **100.0%** | **100.0%** | **100.0%** |
| **Conformidad con Control ISO 27001 A.5.18** | Cumple | Cumple | Cumple | **100.0% Conforme** |

*Nota: En las 30 transiciones de cargo evaluadas en MOVER, se ejecutó exitosamente el retiro de roles heredados del área de origen ($\Delta_{\text{revoke}} = 3$) garantizando que ningún usuario conserve privilegios excedentes.*

---

### Tabla 4: Evaluación Experimental de Idempotencia y Resiliencia ante Reintentos de Red

| Identificador de Prueba | Correlativo de Auditoría | Latencia Original ($t_{\text{orig}}$) | Latencia Reintento ($t_{\text{retry}}$) | Factor de Reducción ($\Delta t$) | Código HTTP Retornado | Efecto Secundario en BD / Cuentas |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Caso IDEMP-01** | `CORR-1A9D58C08045` | 0.4590 s | 0.2388 s | -47.97% | 200 OK | Ninguno (Sin duplicados) |
| **Caso IDEMP-02** | `CORR-6C1D6EE29A8F` | 0.3280 s | 0.2850 s | -13.11% | 200 OK | Ninguno (Sin duplicados) |
| **Caso IDEMP-03** | `CORR-EF1F39014FD6` | 0.3800 s | 0.2499 s | -34.24% | 200 OK | Ninguno (Sin duplicados) |
| **Caso IDEMP-04** | `CORR-99C94ABDEABF` | 0.4120 s | 0.2659 s | -35.46% | 200 OK | Ninguno (Sin duplicados) |
| **Caso IDEMP-05** | `CORR-7603AF694FB5` | 0.2240 s | 0.2395 s | +6.92% | 200 OK | Ninguno (Sin duplicados) |
| **Promedio Muestral** | — | **0.3606 s** | **0.2558 s** | **-29.06%** | **200 OK** | **0 Duplicados detectados** |

*Nota: Ante el reintento de ejecución de un evento con estado `COMPLETED`, el motor FastAPI detecta de inmediato el estado terminal y retorna la ejecución preexistente, logrando una reducción de latencia del 29.06% sin re-aprovisionar conectores.*

---

### Tabla 5: Matriz de Verificación y Cobertura de Controles de Seguridad ISO/IEC 27001:2022

| Cláusula ISO 27001 | Nombre del Control | Mecanismo Técnico Implementado | Evidencia Empírica Verificada | Evaluación |
| :--- | :--- | :--- | :--- | :---: |
| **A.5.15** | Control de Acceso (*Access Control*) | RBAC con permisos atómicos por endpoint y catálogo predefinido departamento-puesto. | Denegación 403 Forbidden para accesos no autorizados y 401 para tokens faltantes. | **Conforme (100%)** |
| **A.5.16** | Gestión de Identidades (*Identity Management*) | Ciclo integral Joiner-Mover-Leaver con registro formal de eventos en base de datos. | 100 eventos procesados con estado sincronizado y persistencia de identificadores de usuario. | **Conforme (100%)** |
| **A.5.18** | Derechos de Acceso (*Access Rights*) | Algoritmo diferencial en Movers y baja definitiva de cuentas en Leavers. | Cero accesos residuales tras el desaprovisionamiento en los 30 casos de baja. | **Conforme (100%)** |
| **A.8.15** | Registro de Eventos (*Logging*) | Registro forense en tabla `audit_logs` con `correlation_id` (UUIDv4) y marcas UTC. | 100/100 eventos con bitácora forense íntegra y trazable punto a punto. | **Conforme (100%)** |
| **NIST Zero Trust** | Verificación Continua (*Continuous Verification*) | Sondeo activo `verify_account_status()` post-aprovisionamiento en conectores. | Verificación de estado de conector confirmada antes de marcar el evento como finalizado. | **Conforme (100%)** |
| **Seguridad IA** | Salvaguarda de No-Autonomía (*Human-in-the-Loop*) | Reglas deterministas de provisión; IA confinada a detección heurística de anomalías. | Ninguna acción de provisión/revocación delegada al componente de IA. | **Conforme (100%)** |

---

### Tabla 6: Comparativa Cuantitativa de Desempeño: Operación Manual vs. Plataforma Automatizada JML

| Criterio de Evaluación Operativa | Operación Manual Tradicional (Mesa de Ayuda IT)* | Plataforma JML Automatizada (Caso 14) | Factor de Aceleración / Ganancia Cuantitativa |
| :--- | :---: | :---: | :---: |
| **Tiempo Medio de Alta (JOINER)** | 8.0 horas (28,800 s) | **0.3938 segundos** | **73,133× más rápido** |
| **Tiempo Medio de Transferencia (MOVER)** | 24.0 horas (86,400 s) | **0.4042 segundos** | **213,755× más rápido** |
| **Tiempo Medio de Baja Crítica (LEAVER)** | 4.0 horas (14,400 s) | **0.2811 segundos** | **51,227× más rápido** |
| **Riesgo de *Privilege Creep* Post-Mover** | Alto (acumulación frecuente) | **0.0% (Cálculo Diferencial)** | Eliminación absoluta de acumulación |
| **Ventana de Vulnerabilidad en Bajas** | 4 a 24 horas con accesos activos | **0.2811 segundos (Inmediata)** | Reducción de superficie de ataque del 99.99% |
| **Trazabilidad y Evidencia de Auditoría** | Tickets dispersos / registros manuales | **Automatizada (UUIDv4 + Hash)** | 100% de eventos auditables en tiempo real |
| **Costo Operativo en Horas-Hombre (100 eventos)** | ~1,160 horas hombre estimadas | **< 1 minuto de cómputo CPU** | Ahorro operativo del 99.9% en labor IT |

*\*Valores de referencia de operación manual basados en estudios de la industria IAM (Ponemon Institute / Gartner Research).*

