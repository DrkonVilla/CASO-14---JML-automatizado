# Limitaciones del Experimento y Amenazas a la Validez
**Evaluación Experimental de la Plataforma JML Security Automation (Caso 14)**

En estricta consonancia con los principios de integridad científica y transparencia metodológica exigidos por revistas Q1, se documentan detalladamente las limitaciones del estudio, distinguiendo taxativamente entre mediciones empíricas observadas, escenarios simulados e hipótesis no verificadas en entornos de producción masiva.

---

## 1. Amenazas a la Validez Externa (Generalización de Resultados)

### 1.1. Conectores IAM en Modo de Simulación de Alta Fidelidad (*Mock Adapters*)
- **Limitación**: Los experimentos se realizaron sobre adaptadores desacoplados de alta fidelidad (`MockIAMAdapter`), los cuales mantienen persistencia en PostgreSQL y simulan de manera determinista los retardos de I/O de red (20 ms a 60 ms por llamada).
- **Impacto**: No se sometió al sistema a las cuotas de peticiones por segundo (*rate limiting* o *API throttling*) que imponen plataformas en la nube pública reales, tales como los límites de peticiones de **Microsoft Graph API** (HTTP 429 *Too Many Requests*) o **Google Workspace Admin SDK Directory API**.
- **Mitigación para Producción**: En entornos reales de gran escala, el sistema debe incorporar una cola de mensajes persistente (por ejemplo, Apache Kafka o RabbitMQ) con políticas de reintento con fluctuación aleatoria (*Exponential Backoff with Full Jitter*).

### 1.2. Sintetización y Tamaño de la Muestra Experimental
- **Limitación**: Se evaluó una cohorte focalizada de 100 colaboradores (40 Joiners, 30 Movers, 30 Leavers).
- **Impacto**: Si bien la muestra es estadísticamente suficiente para estimar la media y la desviación estándar de la latencia en condiciones secuenciales controladas, no reproduce la concurrencia masiva simultánea que experimentan corporaciones multinacionales con más de 50,000 colaboradores en días de corte de nómina o adquisiciones empresariales (*M&A onboarding*).
- **Hipótesis No Verificada**: El rendimiento del pool de conexiones de base de datos bajo ráfagas concurrentes de más de 1,000 eventos por segundo requerirá un clúster de réplicas de lectura de PostgreSQL y múltiples instancias de FastAPI balanceadas con Nginx/HAProxy.

---

## 2. Amenazas a la Validez Interna (Control Experimental y Mediciones)

### 2.1. Despliegue en Entorno de Host Único (*Single-Host Docker Desktop*)
- **Limitación**: Todos los contenedores (`jml_backend`, `jml_n8n`, `jml_postgres`, `jml_frontend`) se ejecutaron dentro de un mismo host físico mediante Docker Compose, comunicándose a través de la red virtual puente local (`jml_network`).
- **Impacto**: La latencia de transporte de paquetes de red interna entre el backend FastAPI y el webhook de n8n es del orden de sub-milisegundos ($\approx 0.1 \text{ ms}$ a $0.5 \text{ ms}$), eliminando los retardos de conmutación de red WAN, VPNs IPSec o pérdidas de paquetes habituales en infraestructuras distribuidas multizona.
- **Diferenciación Científica**: La latencia medida ($\bar{x} = 0.3631 \text{ s}$) representa la **latencia neta de cómputo, serialización y transacción en base de datos**, no la latencia de tránsito de red transcontinental.

### 2.2. Determinismo en las Reglas de Negocio del Dataset
- **Limitación**: Los eventos de transición departamental (MOVER) se derivaron emparejando departamentos de origen y destino con un catálogo preestablecido de 4 áreas y 12 cargos.
- **Impacto**: Aunque se garantizó que todas las transiciones implicaran cambios efectivos en las matrices de permisos ($\Delta_{\text{revoke}} > 0$), la complejidad de las matrices de roles empresariales del mundo real suele involucrar herencias jerárquicas multinivel, grupos anidados de Active Directory y derechos delegados por contexto geográfico que exceden el catálogo evaluado.

---

## 3. Amenazas a la Validez de Constructo (Métricas y Alcance Tecnológico)

### 3.1. Alcance Operativo del Módulo de Inteligencia Artificial
- **Limitación**: El módulo de IA implementado en la aplicación consta de un **escáner heurístico analítico** (detección de patrones de acumulación de privilegios mediante consultas estructuradas a la base de datos) y un **asistente RAG** apoyado en documentación estática de la norma ISO/IEC 27001.
- **Delimitación Explícita**: No se evaluaron modelos de aprendizaje automático profundo supervisado (*Deep Learning*) ni redes neuronales recurrentes para la predicción probabilística de movimientos de personal. Esta decisión arquitectónica responde a la salvaguarda obligatoria de ciberseguridad que prohíbe que modelos estocásticos tomen decisiones críticas de provisión de accesos.

### 3.2. Aprobación Manual en Escenarios con Intervención Humana
- **Limitación**: En los 100 casos automatizados de la cohorte experimental, las solicitudes fueron configuradas para procesamiento directo mediante el motor de orquestación, sin introducir retardos humanos artificiales para la aprobación de gerentes de área.
- **Impacto**: En un flujo corporativo donde se active la segregación de funciones con aprobación requerida, el tiempo total de ciclo (*lead time*) estará dominado por el tiempo de respuesta del usuario aprobador (horas o días), independientemente de que el tiempo de ejecución técnica del sistema siga siendo de $0.36 \text{ segundos}$.

---

## 4. Recomendaciones para Trabajos Futuros y Extensiones de la Investigación

Para ampliar la validez y el alcance de esta investigación en fases posteriores:
1. **Validación en Sandboxes de Nube Pública**: Conectar los adaptadores IAM a cuentas de laboratorio de desarrollo empresarial en Microsoft Azure Active Directory (Tenant E5) y Google Workspace Enterprise, evaluando el impacto del *throttling* y los tiempos de replicación global de directorio.
2. **Pruebas de Carga de Estrés Extremo (*Stress & Chaos Testing*)**: Someter la red Docker a escenarios de inyección de fallos mediante Chaos Engineering (latencia artificial de red, caída intempestiva del contenedor `jml_n8n`, saturación del pool de conexiones de base de datos) para cuantificar el tiempo medio de recuperación (*Mean Time to Recovery* - MTTR).
3. **Modelado Criptográfico Avanzado de Auditoría**: Integrar árboles de Merkle o estructuras *append-only* basadas en cadenas criptográficas inmutables para reforzar el control A.8.15 frente a administradores de base de datos con privilegios maliciosos de sobreescritura.

