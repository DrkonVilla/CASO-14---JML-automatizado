# Limitaciones del Experimento y Análisis de Amenazas a la Validez
**Evaluación Experimental Validada de la Plataforma JML Security Automation (Caso 14)**
*Documento de Transparencia Epistemológica y Rigor Metodológico para Revistas Q1*

---

## 1. Introducción y Marco de Validez

En estricta consonancia con los principios de integridad científica exigidos por revistas de alto impacto (IEEE Transactions on Dependable and Secure Computing, Elsevier Computers & Security, ACM TOSEM) y las directrices metodológicas de `Normas (2).docx`, este documento analiza detalladamente las delimitaciones, supuestos y amenazas a la validez de los resultados experimentales obtenidos.

Se establece una diferenciación epistemológica taxativa entre:
1. **Mediciones Empíricas Observadas**: Datos registrados en tiempo de ejecución sobre el testbed (latencias ASGI, respuestas HTTP, registros forenses en `audit_logs`).
2. **Resultados Derivados**: Estimaciones inferenciales y estadísticas calculadas matemáticamente a partir de los datos observados.
3. **Escenarios Simulados**: Pruebas ejecutadas sobre adaptadores IAM desacoplados de alta fidelidad (`MockIAMAdapter`).
4. **Supuestos de Comparación**: Tiempos de operación manual tradicional de mesa de ayuda IT (4 h, 8 h, 24 h) obtenidos de reportes de la industria (Gartner / Ponemon Institute), los cuales constituyen baselines hipotéticos y no mediciones directas del experimento.

---

## 2. Amenazas a la Validez Externa (Generalización de Resultados)

### 2.1. Adaptadores IAM en Modo de Simulación de Alta Fidelidad
- **Naturaleza de la Limitación**: Las pruebas se ejecutaron utilizando adaptadores desacoplados de alta fidelidad (`MockIAMAdapter`) que emulan el comportamiento determinista de Microsoft Entra ID (Graph API), Active Directory On-Premises (LDAP) y Google Workspace Enterprise Directory API.
- **Amenaza Identificada**: Los conectores simulados no experimentan la latencia variable de la red WAN pública, ni las cuotas de peticiones por segundo (*rate limiting* o *API throttling*, HTTP 429 *Too Many Requests*) impuestas por proveedores SaaS en entornos de producción masiva.
- **Alcance Demostrado**: Los resultados validan la **latencia neta de lógica de negocio, cálculo de políticas RBAC y transaccionalidad ACID en base de datos**, aislando el rendimiento intrínseco del software de las fluctuaciones impredecibles de la red pública de internet.
- **Mitigación para Despliegues Reales**: En infraestructuras corporativas masivas, se recomienda interponer un bus de eventos persistente (Apache Kafka o RabbitMQ) con políticas de reintento exponencial con fluctuación aleatoria (*Exponential Backoff with Full Jitter*).

### 2.2. Tamaño Muestral y Régimen de Carga Secuencial
- **Naturaleza de la Limitación**: La cohorte experimental evaluó 100 eventos discretos (40 JOINER, 30 MOVER, 30 LEAVER) procesados de forma secuencial.
- **Amenaza Identificada**: Aunque una muestra de $N=100$ proporciona potencia estadística suficiente para estimar la media y la desviación estándar bajo condiciones controladas (error estándar $SE = 0.0042\text{ s}$), no refleja el comportamiento bajo ráfagas concurrentes masivas (p. ej., corte de nómina mensual o fusiones y adquisiciones empresariales con miles de colaboradores simultáneos).
- **Delimitación Científica**: El sistema demostró estabilidad y ausencia de degradación temporal ($s=0.0423\text{ s}$); sin embargo, el dimensionamiento de pools de conexiones de base de datos bajo alta concurrencia requerirá pruebas de estrés complementarias con balanceadores de carga Nginx/HAProxy.

---

## 3. Amenazas a la Validez Interna (Control Experimental y Sesgos)

### 3.1. Ausencia de Retardos Humanos en Flujos de Aprobación
- **Naturaleza de la Limitación**: En la campaña principal de 100 eventos, las solicitudes fueron configuradas para procesamiento automatizado directo, evaluando el tiempo de respuesta tecnológico del sistema.
- **Amenaza Identificada**: En flujos corporativos reales donde se exige la intervención humana de gerentes de área para autorizar solicitudes (Segregación de Funciones), el tiempo de ciclo total (*lead time*) estará dominado por el tiempo de respuesta del usuario aprobador (horas o días hábiles).
- **Control Metodológico**: La capacidad del sistema para hacer cumplir la segregación de funciones fue verificada de manera independiente en la suite de pruebas negativas (caso NEG-02), confirmando el bloqueo determinista de autoaprobaciones con código HTTP 403 Forbidden.

### 3.2. Mapeo del Catálogo Corporativo
- **Naturaleza de la Limitación**: Las áreas originales del benchmark de IBM Watson (`Research & Development`, `Sales`, `Human Resources`) fueron mapeadas a un catálogo funcional de 5 departamentos y 6 puestos RBAC preconfigurados.
- **Amenaza Identificada**: Las organizaciones del mundo real suelen presentar jerarquías de roles multinivel, derechos delegados por unidad organizativa geográfica y herencias complejas de grupos anidados en Active Directory.
- **Control Metodológico**: El catálogo implementado garantizó que el 100% de los casos MOVER evaluaran transiciones no triviales con adición y revocación efectiva de permisos ($\Delta_{\text{grant}} > 0, \Delta_{\text{revoke}} > 0$).

---

## 4. Amenazas a la Validez de Constructo (Operacionalización y Métricas)

### 4.1. Verificación Real de la Bitácora Forense
- **Corrección Frente al Experimento Preliminar**: En la versión inicial de la investigación, la trazabilidad de auditoría se asumía como una constante sintética (`audit_trace_complete: True`). En esta versión validada, la completitud se evaluó consultando individualmente la tabla `audit_logs` en base de datos transaccional para cada `correlation_id` (UUIDv4), confirmando la persistencia de 6 campos obligatorios.
- **Impacto Metodológico**: La tasa de trazabilidad del 100.0% reportada en la Tabla 2 y Tabla 6 constituye una **observación física verificada en base de datos** y no una asignación arbitraria de código.

### 4.2. Fórmula Explícita de la Tasa de Revocación
- **Corrección Implementada**: Se eliminó la asignación automática del 100% en `calcular_metricas.py`. Se aplicó la fórmula estricta exigida:
  $$\text{Tasa de Revocación} = \left( \frac{\text{Accesos Cuya Revocación Fue Verificada}}{\text{Total de Accesos que Requerían Revocación}} \right) \times 100$$
- **Resultado Demostrado**: Para los 30 casos LEAVER, se verificaron 90 cuentas suspendidas y 90 sesiones invalidadas sobre un total de 180 accesos auditados, alcanzando una tasa de revocación efectiva del 100.0% con cero accesos residuales no autorizados.

### 4.3. Confinamiento No Autónomo del Módulo de Inteligencia Artificial
- **Delimitación de Alcance**: La plataforma confina la inteligencia artificial a un **escáner analítico heurístico** y un **asistente RAG** para consulta de políticas ISO 27001.
- **Salvaguarda de Ciberseguridad**: Se prohíbe determinísticamente que modelos probabilísticos (LLMs o redes neuronales) ejecuten directivas autónomas de provisión o elevación de privilegios sin supervisión humana calificada (*Human-in-the-Loop*).

---

## 5. Amenazas a la Validez de Conclusión Estadística

### 5.1. Tratamiento del Valor Atípico en LEAVER
- **Observación Registrada**: Se observó una latencia máxima de $0.4566\text{ s}$ en la subcohorte LEAVER (frente a una mediana de $0.0401\text{ s}$), originada por la inicialización en frío de las estructuras de sesiones en base de datos.
- **Rigor Científico**: El valor no fue excluido artificialmente ni recortado de la muestra. Se conservó en todos los cálculos y se representó con un marcador de outlier en el boxplot de la Figura 2 y en la Figura 3.

### 5.2. Aislamiento de Baselines de la Industria
- **Prevención de Causalidad Indebida**: En ningún apartado del informe validado se declara que la plataforma "acelera empíricamente 50,000 veces el proceso manual". Dicha comparación se restringe formalmente a un **contraste referencial frente a baselines documentados en la literatura**, reconociendo que los procesos manuales no fueron cronometrados en este laboratorio.

---

## 6. Recomendaciones y Hoja de Ruta para Trabajos Futuros

Para profundizar la validez científica en investigaciones subsecuentes:
1. **Conexión con Sandboxes de Nube Pública**: Evaluar la plataforma conectada a sandboxes de laboratorio en Microsoft Azure (Tenant E5) y Google Cloud Identity, cuantificando el impacto del *throttling* y los retardos de replicación geográfica de directorios.
2. **Ingeniería de Caos (*Chaos Engineering*)**: Inyectar fallos estocásticos de red y caídas forzadas de servicios durante la orquestación para medir el tiempo medio de recuperación (*Mean Time to Recovery - MTTR*).
3. **Inmutabilidad Criptográfica de Bitácoras**: Incorporar estructuras de árboles de Merkle o cadenas criptográficas *append-only* en la tabla `audit_logs` para blindar la evidencia forense frente a administradores de base de datos maliciosos.

