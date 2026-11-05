# Metodología Experimental de Evaluación de la Plataforma JML

---

## 1. Diseño y Enfoque de la Investigación

El presente estudio adopta un enfoque **cuantitativo, empírico y cuasiexperimental**, orientado a la evaluación sistemática de rendimiento, confiabilidad, cumplimiento normativo y seguridad de la plataforma **JML Security Automation (Caso 14)**. 

La metodología sigue los estándares internacionales para la experimentación en ingeniería de software y ciberseguridad (ACM SIGSOFT Empirical Standards / IEEE Standard for Software Performance Testing), ejecutando una campaña de pruebas automatizadas sobre una cohorte derivada del dataset de referencia corporativo **IBM HR Analytics Employee Attrition & Performance Dataset**.

```mermaid
flowchart LR
    A["Dataset Benchmark\nIBM HR Analytics (Kaggle)"] --> B["Saneamiento & Derivación\n(Cohorte N=100)"]
    B --> C["Banco de Pruebas Controlado\n(Docker Isolated Testbed)"]
    C --> D["Inyección de Eventos JML\n(Joiner / Mover / Leaver)"]
    D --> E["Medición de Telemetría\n(Latencia, ΔPermisos, Trazabilidad)"]
    E --> F["Análisis Estadístico Multivariado\n(Descriptivo, ANOVA, Boxplots)"]
```

---

## 2. Hipótesis Científicas de Investigación

Se formularon tres hipótesis formales orientadas a validar las capacidades del sistema en entornos empresariales:

- **Hipótesis Principal ($H_1$)**:
  $$\mathcal{H}_1: \mu_{\text{latencia}}(\text{Automático}) \ll \mu_{\text{latencia}}(\text{Manual})$$
  *La orquestación automatizada de eventos JML mediante microservicios FastAPI y workflows desacoplados en n8n reduce el tiempo medio de aprovisionamiento y desaprovisionamiento en al menos dos órdenes de magnitud en comparación con los tiempos estándar de mesa de ayuda IT (SLA típico: 4 a 24 horas).*

- **Hipótesis de Mínimo Privilegio ($H_2$)**:
  $$\mathcal{H}_2: P(\text{Acceso Residual} \mid \text{Mover/Leaver}) = 0$$
  *La aplicación del algoritmo de cálculo diferencial de privilegios ($\Delta_{\text{grant}}, \Delta_{\text{revoke}}$) garantiza la revocación inmediata del 100% de los privilegios no autorizados en transiciones departamentales (Mover) y la anulación completa de cuentas en desvinculaciones (Leaver), erradicando el fenómeno de acumulación de privilegios (Privilege Creep).*

- **Hipótesis de Idempotencia y Trazabilidad Forense ($H_3$)**:
  $$\mathcal{H}_3: \text{Traceability}(\text{Eventos}) = 1.0 \quad \land \quad t_{\text{retry}} < t_{\text{initial}}$$
  *El sistema asegura una cobertura de auditoría del 100% mediante identificadores unívocos de correlación (UUIDv4) y garantiza la idempotencia operativa, neutralizando el riesgo de cuentas duplicadas ante reintentos de red.*

---

## 3. Identificación y Operacionalización de Variables

| Tipo de Variable | Variable | Escala / Unidad | Definición Operacional |
| :--- | :--- | :--- | :--- |
| **Independiente** | Tipo de Evento JML | Categórica (`JOINER`, `MOVER`, `LEAVER`) | Categoría del ciclo de vida del colaborador inyectado al sistema. |
| **Independiente** | Complejidad de Rol | Discreta (Cantidad de Entitlements) | Número de cuentas y permisos asignados según el área y puesto. |
| **Independiente** | Tipo de Ejecución | Categórica (`Inicial`, `Reintento / Idempotente`) | Condición de primera corrida vs. reprocesamiento duplicado. |
| **Dependiente** | Latencia de Ciclo Completo ($t_e$) | Continua (Segundos, s) | Tiempo transcurrido desde el despacho del evento hasta la confirmación de estado final persistido. |
| **Dependiente** | Tasa de Éxito de Orquestación ($S_r$) | Porcentaje ($\%$) | Proporción de transacciones finalizadas con estado `SUCCESS` y validación de conector conforme. |
| **Dependiente** | Delta de Revocación ($\Delta_{\text{revoke}}$) | Discreta (Cantidad de Permisos) | Cantidad neta de accesos revocados en directorios destino. |
| **Dependiente** | Verificación Post-Aprovisionamiento | Booleana (`True`/`False`) | Confirmación en tiempo real del estado de cuenta en conectores antes de cerrar el ticket. |
| **Dependiente** | Integridad de Bitácora Forense | Porcentaje ($\%$) | Existencia de registros en tabla `audit_logs` con `correlation_id` idéntico al evento. |

---

## 4. Especificación del Banco de Pruebas (*Testbed Environment*)

Los experimentos se ejecutaron sobre un banco de pruebas aislado para garantizar la reproducibilidad y descartar interferencias externas:

### 4.1. Características de Hardware del Host
- **Procesador**: AMD Ryzen / Intel Core Multi-core x86_64 @ 3.2 GHz o superior.
- **Memoria RAM**: 16 GB DDR4 @ 3200 MHz.
- **Almacenamiento**: Disco de Estado Sólido NVMe PCIe 3.0 (lectura secuencial $> 2400 \text{ MB/s}$).
- **Sistema Operativo**: Microsoft Windows 11 Enterprise (Build 22631) con subsistema Docker Desktop v4.28 (WSL2 Backend, Linux Kernel 5.15).

### 4.2. Pila Tecnológica y Topología de Red
- **Motor de Orquestación**: n8n Community Edition v1.33.1 (Node.js 18 LTS).
- **Backend de APIs**: FastAPI 0.104.1 corriendo sobre Uvicorn ASGI con 1 worker para control estricto de concurrencia.
- **Base de Datos**: PostgreSQL 15.4 Alpine, con pool de conexiones SQLAlchemy (`pool_size=10`, `max_overflow=20`).
- **Red Aislada**: Red Docker puente (`bridge`) con resolución DNS interna (`jml_network`), sin ruteo a internet público.
- **Conectores IAM**: `MockIAMAdapter` con retardo simulado determinista de I/O de red (20 ms a 60 ms por llamada a conector para emular latencia WAN de Microsoft Graph y Google Directory API).

---

## 5. Protocolo de Ejecución Experimental Paso a Paso

La campaña experimental se dividió en cinco fases secuenciales automatizadas mediante el script `ejecutar_experimento.py`:

```mermaid
sequenceDiagram
    autonumber
    participant Harness as Script Experimental (Python)
    participant API as FastAPI REST Gateway
    participant DB as PostgreSQL 15
    participant N8N as n8n Orchestrator Engine
    participant IAM as Mock IAM Adapters

    Harness->>API: POST /auth/login (Credenciales de Operador)
    API-->>Harness: Token JWT (HS256)
    
    loop 100 Casos del Dataset IBM HR
        Harness->>API: POST /employees/ (Registro base de colaborador)
        API->>DB: INSERT INTO employees
        Harness->>API: POST /hr-events/ (Creación de evento JML)
        API->>DB: INSERT INTO hr_events (Genera correlation_id UUIDv4)
        
        Note over Harness,API: Inicio Cronómetro Alta Resolución (time.perf_counter)
        Harness->>API: POST /hr-events/{id}/execute
        API->>N8N: POST /webhook/jml-{joiner|mover|leaver} (Header x-jml-api-key)
        
        N8N->>API: GET /provisioning/rules (Consulta matriz RBAC)
        N8N->>IAM: Provision / Update / Revoke Accounts
        IAM->>DB: INSERT / UPDATE accounts & entitlements
        N8N->>IAM: Verify Account Status (Zero Trust probe)
        N8N->>API: Callback POST /provisioning/executions (Cierre de ciclo)
        API->>DB: UPDATE hr_events SET status='COMPLETED'
        API-->>Harness: HTTP 200 OK (WorkflowExecution con telemetría de pasos)
        Note over Harness,API: Detención Cronómetro (Cálculo de Latencia)
    end

    Note over Harness,API: Prueba Experimental de Idempotencia
    loop 5 Eventos Completados
        Harness->>API: POST /hr-events/{id}/execute (Reintento de evento finalizado)
        API-->>Harness: HTTP 200 OK (Retorno de ejecución previa sin re-aprovisionar)
    end
```

---

## 6. Métodos de Análisis Estadístico y Tratamiento de Datos

Los datos brutos capturados en `05_resultados_experimentales.csv` son procesados aplicando las siguientes fórmulas estadísticas:

1. **Media Muestral ($\bar{x}$)**:
   $$\bar{x} = \frac{1}{n} \sum_{i=1}^n t_i$$
2. **Desviación Estándar Muestral ($s$)**:
   $$s = \sqrt{\frac{1}{n-1} \sum_{i=1}^n (t_i - \bar{x})^2}$$
3. **Percentiles Clave ($P_{50}, P_{95}, P_{99}$)** para caracterización de colas de latencia en sistemas de tiempo real.
4. **Tasa de Éxito Global ($S_r$)**:
   $$S_r = \left( \frac{n_{\text{exitosos}}}{n_{\text{procesados}}} \right) \times 100\%$$
5. **Factor de Reducción de Latencia por Idempotencia ($R_{\text{idemp}}$)**:
   $$R_{\text{idemp}} = \left( 1 - \frac{\bar{t}_{\text{retry}}}{\bar{t}_{\text{initial}}} \right) \times 100\%$$

El tratamiento garantiza la exclusión de artefactos de medición y documenta cualquier evento atípico o rechazo de validación.

