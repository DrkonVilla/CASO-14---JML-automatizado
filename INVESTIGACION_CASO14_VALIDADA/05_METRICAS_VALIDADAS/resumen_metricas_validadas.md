# Resumen Ejecutivo de Métricas Científicas Validadas
**Plataforma JML Security Automation (Caso 14) – Estudio Empírico Validado**

---

## 1. Clasificación Epistemológica de Resultados

En estricto cumplimiento de las directrices metodológicas de `Normas (2).docx`, los resultados se segregan taxativamente en cuatro dominios:

- **A. Resultados Observados**: Mediciones directas en tiempo de ejecución (latencias vía `time.perf_counter()`, estados de transacción, códigos HTTP, registros en `audit_logs`).
- **B. Resultados Derivados**: Estadísticos matemáticos inferidos (media, mediana, percentiles P95/P99, desviación estándar, intervalos de confianza al 95%).
- **C. Escenarios Simulados**: Pruebas sobre conectores IAM simulados (`MockIAMAdapter`) bajo condiciones deterministas.
- **D. Supuestos de Comparación**: Tiempos de operación manual de mesa de ayuda IT (4 h, 8 h, 24 h) declarados explícitamente como baselines hipotéticos de la industria, sin atribuirles causalidad empírica directa.

---

## 2. Síntesis de Métricas de Rendimiento Temporal

| Fase JML | Tamaño Muestral ($N$) | Media ($ar{x}$) | Desv. Est. ($s$) | Error Est. ($SE$) | Mediana ($P_{50}$) | $P_{95}$ | $P_{99}$ | IC 95% |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **JOINER** | 40 | **0.0447 s** | 0.0034 s | 0.0005 s | **0.0440 s** | 0.0495 s | 0.0563 s | [0.0436, 0.0457] |
| **MOVER** | 30 | **0.0386 s** | 0.0029 s | 0.0005 s | **0.0383 s** | 0.0427 s | 0.0461 s | [0.0376, 0.0397] |
| **LEAVER** | 30 | **0.0563 s** | 0.0769 s | 0.0140 s | **0.0401 s** | 0.0839 s | 0.3581 s | [0.0288, 0.0839] |
| **GLOBAL CONSOLIDADO** | 100 | **0.0464 s** | 0.0423 s | 0.0042 s | **0.0415 s** | 0.0484 s | 0.1205 s | [0.0381, 0.0547] |

---

## 3. Dinámica de Privilegios y Gobernanza IAM

- **Tasa de Éxito de Orquestación**: 100.0%
- **Cobertura Real de Auditoría**: 100.0% (Verificada en tabla `audit_logs` con `correlation_id`)
- **Verificación Zero Trust Post-Aprovisionamiento**: 100.0%
- **Tasa de Revocación en Bajas (LEAVER)**: 100.0% (Calculada como accesos verificados revocados / accesos requeridos a revocar)
- **Tasa de Cuentas Inhabilitadas**: 100.0%
- **Accesos Residuales No Autorizados**: 0 (0.0%)

---

## 4. Idempotencia y Pruebas Negativas

- **Reducción de Latencia en Reintentos de Red**: 87.9%
- **Cuentas Duplicadas Creadas**: 0 (Garantía de idempotencia relacional)
- **Entitlements Duplicados**: 0
- **Resiliencia en Pruebas Negativas**: 83.33% de escenarios controlados exitosamente gestionados.
