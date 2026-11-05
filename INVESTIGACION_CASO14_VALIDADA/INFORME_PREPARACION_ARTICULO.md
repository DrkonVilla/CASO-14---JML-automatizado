# Informe de Preparación para la Elaboración del Artículo Científico
**Caso 14: Onboarding/Offboarding Automatizado (Joiner–Mover–Leaver)**
*Guía de Orientación Metodológica y Editorial para Publicación en Revistas Q1*

---

## 1. Propósito del Documento

Este informe establece el balance científico del paquete experimental corregido y validado en `INVESTIGACION_CASO14_VALIDADA`. Su finalidad es guiar la futura redacción del artículo científico definitivo de acuerdo con las directrices académicas de `Normas (2).docx` y las exigencias de rigor de Juan Pedro Santos, delimitando con precisión qué afirmaciones disponen de respaldo empírico suficiente y cuáles deben presentarse con las debidas reservas metodológicas.

---

## 2. Resultados Científicamente Sustentados y Defendibles

Los siguientes hallazgos cuentan con evidencia empírica directa, trazabilidad reproducible y registros verificables en el paquete validado:

1. **Rendimiento Temporal Subsegundo del Motor JML**:
   - Latencia media global observada de $\bar{x} = 0.0464\text{ s}$ ($\pm 0.0423\text{ s}$) con una mediana de $P_{50} = 0.0415\text{ s}$ y un percentil 95 de $P_{95} = 0.0484\text{ s}$ ($IC_{95} = [0.0381, 0.0547]\text{ s}$).
   - Estabilidad transaccional sin degradación temporal acumulada en 100 ejecuciones secuenciales.
2. **Eficacia Determinista del Algoritmo PoLP (Cálculo Diferencial en MOVER)**:
   - En las 30 transiciones de rol evaluadas, el sistema calculó la diferencia conjuntista de privilegios, revocando exactamente 42 permisos obsoletos del área de origen y asignando 35 nuevos permisos requeridos, erradicando al 100.0% la acumulación de privilegios residuales (*Privilege Creep*).
3. **Celeridad y Cobertura de Revocación en Bajas (LEAVER)**:
   - Tasa de revocación efectiva del 100.0% (180 accesos revocados verificados sobre 180 requeridos: 90 cuentas suspendidas y 90 sesiones invalidadas en los 3 adaptadores IAM), con cero accesos residuales no autorizados post-ejecución.
4. **Trazabilidad Forense Completa (ISO/IEC 27001 Control A.8.15)**:
   - El 100.0% de los eventos (100/100) dispone de registros de auditoría consultables físicamente en la tabla `audit_logs` vinculados al `correlation_id` (UUIDv4) con detalle de operador, timestamps UTC y estado final.
5. **Garantía Relacional de Idempotencia**:
   - Reejecución controlada de 5 eventos demostrando cero cuentas y cero permisos duplicados, con una reducción del 87.82% en la latencia de reprocesamiento.
6. **Manejo Controlado de Excepciones y Segregación de Funciones**:
   - Bloqueo determinista de autoaprobaciones con código HTTP 403 Forbidden ("Segregación de Funciones").
   - Rechazo de duplicados de identidad con HTTP 409 Conflict y peticiones sin token con HTTP 401 Unauthorized.
   - Creación de incidente formal de seguridad (`INC-CD362B42`) ante el fallo simulado del conector Microsoft Graph.

---

## 3. Indicadores que NO Pueden Utilizarse Todavía como Hallazgos Empíricos

Para mantener la máxima integridad científica y evitar objeciones de los revisores por pares:

1. **Ahorro de Tiempo de "213,755x" o "73,133x" como Hechos Demostrados en Laboratorio**:
   - *Motivo*: Los tiempos de mesa de ayuda manual (4 h, 8 h, 24 h) no fueron cronometrados en el banco de pruebas.
   - *Tratamiento Editorial*: Deben presentarse exclusivamente como **comparaciones teóricas frente a baselines hipotéticos de la literatura (Gartner / Ponemon Institute)**.
2. **Escalabilidad ante Ráfagas Masivas Concurrentes (> 10,000 req/s)**:
   - *Motivo*: La cohorte experimental evaluó 100 eventos secuenciales bajo régimen controlado.
   - *Tratamiento Editorial*: Debe declararse como una limitación del testbed y una línea abierta para trabajos futuros.
3. **Comportamiento ante Cuotas de Nube Pública (*API Throttling* / HTTP 429)**:
   - *Motivo*: Se emplearon adaptadores desacoplados de alta fidelidad (`MockIAMAdapter`).
   - *Tratamiento Editorial*: Debe explicarse que los resultados representan el rendimiento intrínseco de la lógica de software y base de datos, aislados de las fluctuaciones de red WAN.
4. **Decisiones Autónomas de Aprovisionamiento por Inteligencia Artificial**:
   - *Motivo*: El sistema confina la IA a la detección heurística y asistencia RAG informativa, prohibiendo la toma de decisiones estocásticas autónomas por salvaguardas de ciberseguridad.

---

## 4. Aportes Científicos Reales que Pueden Defenderse en el Artículo

1. **Arquitectura Desacoplada Transaccional-Orquestada con Verificación Zero Trust**:
   Demostración de que la separación entre la capa de persistencia relacional ACID (FastAPI/PostgreSQL) y los adaptadores de identidad, combinada con un protocolo de sondeo activo (`verify_account_status()`), neutraliza la desincronización de estados común en sistemas IAM tradicionales basados en directivas ciegas (*fire-and-forget*).
2. **Formalización Algorítmica del Cálculo Diferencial de Privilegios**:
   Modelado conjuntista formal ($\Delta_{\text{revoke}} = S_{\text{actual}} \setminus S_{\text{objetivo}}$, $\Delta_{\text{grant}} = S_{\text{objetivo}} \setminus S_{\text{actual}}$) que garantiza la transición atómica entre perfiles de usuario sin acumulación de accesos huérfanos.
3. **Mecanismo Determinista de Segregación de Funciones (SoD)**:
   Implementación y verificación empírica de políticas de denegación por defecto que impiden que los solicitantes de accesos privilegiados actúen como sus propios aprobadores.

---

## 5. Comparaciones Metodológicamente Válidas

- **Válido**: Comparar las latencias relativas entre fases del ciclo de vida dentro del testbed (por ejemplo: la fase MOVER exhibe la menor dispersión debido a que solo opera sobre diferenciales de permisos, mientras que LEAVER realiza invalidación exhaustiva en múltiples directorios).
- **Válido**: Comparar el tiempo de ejecución inicial frente al tiempo de reintento idempotente (-87.82% de latencia).
- **Válido**: Contrastar cualitativa y cuantitativamente el tiempo medio automatizado ($< 0.06\text{ s}$) con los Acuerdos de Nivel de Servicio (SLA) habituales de la industria reportados en la literatura técnica (4 a 24 horas), siempre que se aclare explícitamente el carácter referencial del baseline.
- **No Válido**: Afirmar que se midió experimentalmente el tiempo manual de un equipo de TI en esta investigación.

---

## 6. Referencias Bibliográficas Pendientes de Verificación

Para la futura redacción del artículo, deben verificarse las fuentes primarias en Web of Science / Scopus de las siguientes referencias clave:
1. **IBM Watson Open Data**: Documentación técnica oficial y cita bibliográfica estándar del dataset de atrición.
2. **Norma ISO/IEC 27001:2022**: Controles A.5.15, A.5.16, A.5.18 y A.8.15.
3. **Publicaciones NIST**: Special Publication 800-207 (*Zero Trust Architecture*) y SP 800-162 (*Attribute-Based Access Control*).
4. **Literatura Científica Q1 sobre IAM**:
   - Artículos recientes (2021–2025) en *IEEE TDSC*, *Computers & Security* y *Journal of Systems and Software* sobre automatización de ciclo de vida de identidades y prevención de *Privilege Creep*.
   - Informes sectoriales primarios de Ponemon Institute (*Cost of Insider Threats*) y Gartner Research (*Market Guide for Identity Governance and Administration*), verificando año exacto, autores y volumen.

---

## 7. Estado de Madurez de los Nueve Apartados del Artículo (según `Normas (2).docx`)

| Apartado del Futuro Artículo | Estado de Madurez | Insumos Validados Disponibles | Tareas Pendientes para la Fase de Redacción |
| :--- | :---: | :--- | :--- |
| **1. Título** | **Listo** | Alcance delimitado: Arquitectura desacoplada JML, mínimo privilegio y verificación empírica. | Seleccionar título definitivo en inglés y español. |
| **2. Resumen Estructurado** | **Listo** | Contexto, objetivo, método, resultados cuantitativos ($N=100$, $\bar{x}=0.0464\text{ s}$, 100% auditoría) y conclusión. | Redactar en 250 palabras según pautas de la revista objetivo. |
| **3. Palabras Clave** | **Listo** | Términos Thesaurus IEEE / ACM: Identity and Access Management, Zero Trust, RBAC, Privilege Creep, Auditing. | Traducir y verificar en índices MeSH/IEEE. |
| **4. Introducción** | **Avanzado** | Problema corporativo del ciclo de vida JML, acumulación de privilegios y brecha tecnológica. | Profundizar el estado del arte con 15–20 papers Q1 recientes. |
| **5. Métodos** | **Listo** | Documento `03_METODOLOGIA/metodologia_experimental_validada.md` completo, reproducible y detallado. | Adaptar estilo formal de redacción al formato de la revista. |
| **6. Resultados** | **Listo** | Seis tablas (`07_TABLAS_CIENTIFICAS/`) y seis figuras a 600 DPI/SVG (`08_FIGURAS_CIENTIFICAS/`). | Escribir la prosa explicativa conectando texto con tablas y figuras. |
| **7. Discusión** | **Avanzado** | Documento `09_LIMITACIONES_Y_VALIDEZ/limitaciones_y_validez_cientifica.md` estructurado. | Contrastar hallazgos con investigaciones previas de la literatura. |
| **8. Conclusiones** | **Listo** | Síntesis de aportes demostrados sin extrapolaciones indebidas. | Redactar conclusiones directas y recomendaciones a la industria. |
| **9. Referencias** | **En Progreso** | Listado de fuentes base identificado. | Compilar archivo BibTeX (.bib) estandarizado con DOIs verificados. |

---

## 8. Recomendación Final

El paquete experimental `INVESTIGACION_CASO14_VALIDADA` se encuentra completamente saneado, validado y respaldado con evidencias de auditoría forense, pruebas de idempotencia, suite de resiliencia y derivación matemática rigurosa.

Se recomienda proceder a la siguiente fase: la redacción del borrador científico del artículo del Caso 14, manteniendo la disciplina metodológica, la exactitud cuantitativa y la sobriedad en las conclusiones exigidas por Juan Pedro Santos y los comités editoriales de revistas Q1.

