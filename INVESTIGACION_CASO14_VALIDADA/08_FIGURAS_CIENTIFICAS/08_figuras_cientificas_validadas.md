# Figuras Científicas Validadas de Resultados Experimentales
**Plataforma JML Security Automation (Caso 14) – Estudio Empírico Orientado a Revistas Q1**

---

### Figura 1: Arquitectura de Microservicios Orquestados y Seguridad de Integraciones JML
- **Archivos Generados**: `fig1_arquitectura_orquestacion.png` (600 DPI) y `fig1_arquitectura_orquestacion.svg` (vectorial).
- **Descripción**: Representa la topología de desacoplamiento entre el portal web de usuario (React 18 / Vite), el backend API REST (FastAPI ASGI con control RBAC y firma HS256), la base de datos relacional transaccional (PostgreSQL / SQLite con garantías ACID y telemetría forense), el motor de orquestación asíncrono (n8n Community Edition) y los adaptadores de identidad empresarial (`MockIAMAdapter` emulando Microsoft Entra ID, Active Directory y Google Workspace).
- **Evidencia Empírica de Soporte**: Protocolo de comunicación con autenticación por cabeceras (`Bearer JWT`, `x-jml-api-key`), esquema relacional en `backend/app/models/` y sondeo activo `verify_account_status()`.

---

### Figura 2: Distribución Empírica de Latencias de Procesamiento por Tipo de Evento JML
- **Archivos Generados**: `fig2_distribucion_latencias_boxplots.png` (600 DPI) y `fig2_distribucion_latencias_boxplots.svg`.
- **Descripción**: Diagrama de cajas y bigotes (*boxplots*) que ilustra la dispersión y los valores atípicos de las latencias observadas para JOINER ($n=40$), MOVER ($n=30$), LEAVER ($n=30$) y el consolidado GLOBAL ($N=100$).
- **Valores Medianos Reportados**:
  - JOINER: $0.0440\text{ s}$ ($IQR = 0.0034\text{ s}$)
  - MOVER: $0.0383\text{ s}$ ($IQR = 0.0030\text{ s}$)
  - LEAVER: $0.0401\text{ s}$ ($IQR = 0.0049\text{ s}$)
  - GLOBAL: $0.0415\text{ s}$ ($IQR = 0.0060\text{ s}$)
- **Nota Metodológica**: Se identificó un valor atípico de $0.4566\text{ s}$ en LEAVER debido a la inicialización y bloqueo de concurrencia en la tabla de sesiones relacionales, documentado de manera transparente.

---

### Figura 3: Telemetría de Latencia en Tiempo Real para los 100 Eventos Experimentales
- **Archivos Generados**: `fig3_rendimiento_temporal_eventos.png` (600 DPI) y `fig3_rendimiento_temporal_eventos.svg`.
- **Descripción**: Dispersión temporal secuencial de las 100 ejecuciones experimentales con bandas sombreadas para cada fase del ciclo de vida y una curva de media móvil ($k=5$).
- **Hallazgo Observado**: La media móvil converge hacia la media global ($\bar{x} = 0.0464\text{ s}$), exhibiendo una alta estabilidad transaccional sin degradación temporal acumulada ni fugas de memoria en el servidor ASGI.

---

### Figura 4: Comparación entre Permisos Esperados y Permisos Observados en Procesos JML
- **Archivos Generados**: `fig4_comparacion_permisos_esperados_vs_observados.png` (600 DPI) y `fig4_comparacion_permisos_esperados_vs_observados.svg`.
- **Descripción**: Gráfico de barras agrupadas que compara estrictamente las directivas calculadas por la matriz de políticas RBAC frente a los cambios de estado efectivos observados en los conectores IAM.
- **Resultados de Gobernanza**:
  - Permisos Concedidos en JOINER: 120 esperados vs. 120 observados.
  - Permisos Asignados en MOVER: 35 esperados vs. 35 observados.
  - Permisos Revocados en MOVER: 42 esperados vs. 42 observados.
  - Cuentas Inhabilitadas en LEAVER: 90 esperadas vs. 90 observadas.
  - Sesiones Invalidadas en LEAVER: 90 esperadas vs. 90 observadas.
  - Accesos residuales no autorizados: 0 (0.0%). Concordancia del 100.0%.

---

### Figura 5: Rendimiento Medido y Comparativa con Baselines Hipotéticos de la Industria
- **Archivos Generados**: `fig5_comparativa_tiempos_observados_vs_baselines.png` (600 DPI) y `fig5_comparativa_tiempos_observados_vs_baselines.svg`.
- **Descripción**: Panel dual con fondo claro:
  - **Panel A**: Latencias medias empíricas observadas en el banco de pruebas JML (JOINER: 0.0447 s, MOVER: 0.0386 s, LEAVER: 0.0563 s), con barras de error correspondientes al error estándar de la media ($SE$).
  - **Panel B**: Comparativa en escala logarítmica frente a los tiempos de SLA manuales de mesa de ayuda IT reportados en la literatura internacional (Gartner Research / Ponemon Institute: 8 h, 24 h, 4 h).
- **Advertencia Científica Expresa**: Los tiempos de mesa de ayuda manual se presentan estrictamente como **supuestos hipotéticos de literatura** y no como resultados experimentales medidos en el testbed.

---

### Figura 6: Cobertura Real de Auditoría, Trazabilidad y Verificación de Controles ISO/IEC 27001
- **Archivos Generados**: `fig6_trazabilidad_auditoria_cobertura.png` (600 DPI) y `fig6_trazabilidad_auditoria_cobertura.svg`.
- **Descripción**: Gráfico de barras horizontales que sintetiza la tasa de cumplimiento empírico de las directivas de seguridad de la información:
  - ISO 27001 A.5.15 (Access Control RBAC): 100.0%
  - ISO 27001 A.5.16 (Identity Lifecycle): 100.0%
  - ISO 27001 A.5.18 (Access Rights PoLP): 100.0%
  - ISO 27001 A.8.15 (Logging Forense `correlation_id`): 100.0%
  - NIST Zero Trust (`verify_account_status()` Probe): 100.0%
  - Idempotencia de Red (Zero Duplicate Side-Effects): 100.0%
  - Resiliencia ante Fallos (Pruebas Negativas): 83.33% (5 de 6 escenarios gestionados sin degradación crítica).

