# Informe de Auditoría y Validación Experimental
**Plataforma JML Security Automation (Caso 14)**
*Certificación de Integridad Empírica y Reproducibilidad Metodológica*

---

## 1. Alcance y Objetivos de la Auditoría

Se ejecutó una auditoría exhaustiva sobre los componentes experimentales de la investigación del Caso 14 (Gestión de Identidades Joiner–Mover–Leaver), evaluando el código, los datos fuente, las bitácoras de ejecución, las tablas y las figuras científicas previas.

El objetivo fue identificar y subsanar inconsistencias metodológicas, asignaciones sintéticas no verificadas y afirmaciones sin respaldo empírico, produciendo un paquete de investigación científicamente defendible ante comités editoriales de revistas Q1 (Scopus / Web of Science).

---

## 2. Hallazgos de la Auditoría Inicial y Diagnóstico de Archivos

| Componente Auditado | Archivo Afectado | Deficiencia Identificada en Diagnóstico | Nivel de Riesgo | Estado de Remediación |
| :--- | :--- | :--- | :---: | :---: |
| **Procedencia de Datos** | `generar_dataset.py` | Datos inventados mediante listas fijas y fórmulas aritméticas (`age = 22 + (i*7)%38`), sin utilizar el archivo real del dataset IBM HR. | **CRÍTICO** | **Subsanado**: Dataset auténtico recuperado (SHA-256 verificado), preprocesado con semilla 42 y 30 bajas vinculadas a atrición real. |
| **Integridad de Auditoría** | `ejecutar_experimento.py` | Asignación directa sintética: `"audit_trace_complete": True`. No se consultaba la base de datos real. | **CRÍTICO** | **Subsanado**: Eliminación de la constante; verificación real mediante consulta a `audit_logs`, `workflow_steps` y `provisioning_log`. |
| **Métrica de Revocación** | `calcular_metricas.py` | Tasa fijada artificialmente en 100.0% si `total_events > 0`, sin calcular la proporción de accesos revocados. | **ALTO** | **Subsanado**: Implementación de la fórmula estricta: $(\text{Revocados Verificados} / \text{Requeridos a Revocar}) \times 100$. |
| **Motor de Ejecución** | `ejecutar_experimento.py` | Valor predeterminado `"N8N_ENGINE"` que encubría la ejecución directa cuando n8n no participaba en la llamada. | **MEDIO** | **Subsanado**: Registro transparente y exacto del motor real (`INTERNAL_DIRECT`). |
| **Pruebas de Idempotencia** | `ejecutar_experimento.py` | Solo comprobaba código HTTP 200 sin verificar ausencia de cuentas o permisos duplicados en base de datos. | **ALTO** | **Subsanado**: Comprobación física de estado antes y después del reintento ($\Delta_{\text{cuentas}} = 0, \Delta_{\text{entitlements}} = 0$). |
| **Pruebas Negativas** | Campaña previa | Ausencia de suite de pruebas negativas para evaluar comportamiento del sistema ante fallos de conectores o accesos no autorizados. | **MEDIO** | **Subsanado**: Ejecución de suite de 6 pruebas negativas (fallo IAM, SoD, duplicados, 404, 401, redundancia). |
| **Comparativa de Tiempos** | `generar_figuras.py` (Fig. 5) | Presentaba ahorros de tiempo manuales (4h, 8h, 24h) y aceleraciones de "213,755x" como resultados medidos en el testbed. | **CRÍTICO** | **Subsanado**: Reestructuración de la Figura 5; los tiempos manuales se reclasificaron como **supuestos hipotéticos de literatura**. |
| **Figuras Científicas** | `fig4_matriz_confusion...` | Denominación incorrecta de "matriz de confusión" para un gráfico de barras sin tarea de clasificación. | **MEDIO** | **Subsanado**: Reemplazo por gráfico de comparación entre permisos esperados y permisos observados. |

---

## 3. Dictamen de Validación por Apartado

### 3.1. Procedencia del Dataset Público (Corrección 1)
- **Dictamen**: **VALIDADO CONFORME**.
- **Evidencia**: Se incorporó el archivo original `WA_Fn-UseC_-HR-Employee-Attrition.csv` (1,470 filas, 35 variables, SHA-256 `a5c31e38bd7fafc9bc333884eb181b06b41b8e5e488e8f7ccb27199fb3be7659`). El script `preprocesar_dataset.py` selecciona reproduciblemente $N=100$ casos y declara formalmente los eventos JML como escenarios experimentales simulados.

### 3.2. Métricas Reales de Auditoría y Revocación (Corrección 2)
- **Dictamen**: **VALIDADO CONFORME**.
- **Evidencia**: Cada uno de los 100 eventos cuenta con verificación en base de datos de su `correlation_id` en `audit_logs`, pasos en `workflow_steps` y logs en `provisioning_log`. En los 30 casos LEAVER se comprobó la suspensión de 90 cuentas y la invalidación de 90 sesiones (180 accesos verificados de 180 que requerían revocación), certificando una tasa de revocación del 100.0% con cero accesos residuales.

### 3.3. Mediciones Reales frente a Estimaciones (Corrección 3)
- **Dictamen**: **VALIDADO CONFORME**.
- **Evidencia**: Se segregaron los resultados en Observados, Derivados, Simulados y Supuestos de Comparación. Las latencias fueron medidas con `time.perf_counter()` ($\bar{x} = 0.0464\text{ s}$, $P_{50} = 0.0415\text{ s}$). Los tiempos de mesa de ayuda manual se presentan exclusivamente como baselines hipotéticos de la literatura.

### 3.4. Resiliencia, Idempotencia y Pruebas Negativas
- **Dictamen**: **VALIDADO CONFORME**.
- **Evidencia**: La prueba de idempotencia sobre 5 eventos confirmó una reducción de latencia del 87.82% con cero cuentas o permisos duplicados. La suite de pruebas negativas demostró la captura adecuada de fallos de conector (generando el incidente `INC-CD362B42`), el bloqueo de autoaprobaciones por segregación de funciones (403 Forbidden) y el rechazo de peticiones no autenticadas (401 Unauthorized).

---

## 4. Conclusión de la Auditoría

El paquete de investigación consolidado en la carpeta `INVESTIGACION_CASO14_VALIDADA` satisface íntegramente los estándares de rigor empírico, transparencia epistemológica y reproducibilidad exigidos por publicaciones científicas indexadas en el primer cuartil (Q1) de Scopus y Web of Science.

