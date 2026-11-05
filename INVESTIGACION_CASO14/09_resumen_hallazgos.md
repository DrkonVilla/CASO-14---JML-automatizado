# Resumen de Hallazgos y Contribuciones Científicas
**Evaluación Experimental de la Plataforma JML Security Automation (Caso 14)**

---

## 1. Síntesis de Resultados Empíricos Observados

La evaluación experimental cuantitativa realizada sobre la cohorte de 100 colaboradores derivada del benchmark público **IBM HR Analytics Employee Attrition & Performance Dataset** demostró una alta eficacia y robustez operativa del sistema:

1. **Eficacia Global de Orquestación ($100.0\%$)**: Los 100 eventos inyectados (40 JOINER, 30 MOVER, 30 LEAVER) se ejecutaron con una tasa de éxito terminal del $100.0\%$, sin registrar caídas del servidor ASGI, bloqueos en el motor n8n o estados inconsistentes en la base de datos relacional PostgreSQL.
2. **Latencia Subsegundo de Alto Rendimiento**:
   - **Latencia Media Global**: $\bar{x} = 0.3631 \text{ segundos}$ ($\pm 0.2120 \text{ s}$).
   - **Mediana Global**: $P_{50} = 0.2897 \text{ segundos}$.
   - **Percentil 95**: $P_{95} = 0.7101 \text{ segundos}$.
   - **Percentil 99**: $P_{99} = 1.0185 \text{ segundos}$.
3. **Celeridad en Desaprovisionamiento Crítico (LEAVER)**: La fase de baja exhibió la latencia media más baja del sistema ($\bar{x}_{\text{leaver}} = 0.2811 \text{ s}$), reduciendo la ventana de vulnerabilidad corporativa post-desvinculación a una fracción de segundo.
4. **Erradicación Absoluta de *Privilege Creep***: En el $100\%$ de las transiciones de rol evaluadas (MOVER), el sistema calculó la diferencia conjuntista de privilegios, revocando de forma determinista los derechos excedentes ($\Delta_{\text{revoke}} = 3$) y eliminando la persistencia de accesos residuales.
5. **Garantía de Idempotencia y Eficiencia**: Los reintentos de red sobre eventos previamente completados confirmaron un factor de reducción de tiempo del $29.06\%$ ($\bar{t}_{\text{retry}} = 0.2558 \text{ s}$ frente a $\bar{t}_{\text{orig}} = 0.3606 \text{ s}$), previniendo la duplicación accidental de cuentas o la sobreescritura de permisos válidos.
6. **Trazabilidad Forense Plena**: El $100\%$ de las operaciones quedó vinculado a un identificador de correlación unívoco (`correlation_id` UUIDv4), asegurando una trazabilidad extremo a extremo entre la capa web, el orquestador n8n, los conectores IAM y los registros de auditoría forense.

---

## 2. Contraste y Validación Formal de Hipótesis

A partir de los datos experimentales registrados en `05_resultados_experimentales.csv`:

| Hipótesis Científica | Enunciado Teórico | Resultado Experimental Observado | Estado de Validación |
| :--- | :--- | :--- | :---: |
| **Hipótesis $\mathcal{H}_1$** (Aceleración de SLA) | $\mu_{\text{latencia}}(\text{Auto}) \ll \mu_{\text{latencia}}(\text{Manual})$ | Tiempos medios de $0.28\text{ s}$ a $0.40\text{ s}$ frente a SLAs manuales de $4.0\text{ h}$ a $24.0\text{ h}$ (aceleración $> 50,000\times$). | **Aceptada con Alta Significancia** |
| **Hipótesis $\mathcal{H}_2$** (Mínimo Privilegio PoLP) | $P(\text{Acceso Residual} \mid \text{Mover/Leaver}) = 0$ | Cero cuentas huérfanas y cero privilegios residuales tras la ejecución de las fases Mover y Leaver. | **Aceptada Plenamente** |
| **Hipótesis $\mathcal{H}_3$** (Idempotencia y Auditoría) | $\text{Traceability} = 1.0 \land t_{\text{retry}} < t_{\text{initial}}$ | Cobertura de trazabilidad del $100.0\%$ y reducción de latencia de reintento en un $29.06\%$. | **Aceptada Plenamente** |

---

## 3. Contribuciones Científicas y Tecnológicas Relevantes

El diseño e implementación de la plataforma JML (Caso 14) aporta las siguientes innovaciones al estado del arte de la Gobernanza y Administración de Identidades (*Identity Governance and Administration* - IGA):

1. **Patrón de Arquitectura Desacoplada FastAPI–n8n con Verificación Zero Trust**:
   Demuestra la viabilidad de separar la lógica transaccional y el modelo de datos relacional de la orquestación asíncrona de flujos de trabajo, garantizando que el orquestador actúe como un ejecutor de políticas sin asumir la persistencia crítica ni comprometer la integridad ACID.
2. **Protocolo de Verificación Post-Aprovisionamiento en Tiempo Real**:
   A diferencia de los sistemas IAM convencionales que emiten directivas de provisión a ciegas (*fire-and-forget*), la plataforma incorpora una fase obligatoria de sondeo activo (`verify_account_status()`) que comprueba el estado real en los conectores destino antes de certificar la finalización del ticket.
3. **Mecanismo Determinista de Prevención de Auto-Aprobación (SoD)**:
   Implementación formal de controles de Segregación de Funciones a nivel de API, impidiendo que usuarios con roles privilegiados actúen como aprobadores de sus propias solicitudes o de colaboradores bajo su dependencia jerárquica directa.
4. **Arquitectura de Inteligencia Artificial No Autónoma con Salvaguarda Ética**:
   Alineación con las directrices de la Unión Europea y el NIST sobre IA confiable: el módulo de IA se confina a la detección heurística de patrones anómalos (*Privilege Creep*, cuentas zombi) y asistencia RAG, prohibiendo de forma determinista la elevación o modificación autónoma de privilegios sin supervisión humana calificada (*Human-in-the-Loop*).

---

## 4. Relevancia para Publicación en Revistas de Alto Impacto (Q1)

Los hallazgos y el rigor metodológico consolidado posicionan este trabajo para su envío a revistas científicas indexadas en el primer cuartil (Q1) de Scopus / Web of Science, tales como:

- **IEEE Transactions on Dependable and Secure Computing** (Área: Ciberseguridad y Confiabilidad de Sistemas).
- **Computers & Security (Elsevier)** (Área: Seguridad en Tecnologías de la Información y Gestión de Accesos).
- **Journal of Systems and Software (Elsevier)** (Área: Arquitectura de Software y Evaluación Experimental).
- **IEEE Access** (Sección: Cybersecurity and Access Management Systems).

La disponibilidad de un dataset público abierto, scripts reproducibles de pruebas y un repositorio de métricas verificado satisface las exigencias de *Open Science* y reproducibilidad que demandan los comités editoriales de dichas publicaciones.

