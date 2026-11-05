# Catálogo y Documentación de Figuras Científicas
**Plataforma JML Security Automation (Caso 14) – Estudio Empírico Orientado a Q1**

Todas las figuras fueron generadas con fondo blanco neutro, resolución de **ultra alta definición nativa a 600 DPI** (estándar para imprenta y edición científica de revistas IEEE / Elsevier), tipografías científicas sans-serif legibles, ejes debidamente acotados con unidades físicas del Sistema Internacional y guardadas en formato PNG en el subdirectorio `INVESTIGACION_CASO14/figuras/`.

---

## Figura 1: Arquitectura de Microservicios Orquestados y Seguridad de Integraciones JML

- **Archivo**: `figuras/fig1_arquitectura_orquestacion.png`
- **Dimensiones**: $6000 \times 3600 \text{ px}$ (600 DPI nativo, formato apaisado)

```
[Ver figura en: figuras/fig1_arquitectura_orquestacion.png]
```

### Descripción Técnica y Justificación
La Figura 1 ilustra el flujo de comunicación y el desacoplamiento arquitectónico entre las cuatro capas de la plataforma:
1. **Capa de Presentación**: React 18 / Vite que consume la API REST mediante canales protegidos por tokens Bearer JWT firmados con algoritmo HS256.
2. **Capa de Lógica de Negocio (FastAPI)**: Administra la máquina de estados de colaboradores y eventos de RR. HH., gobernanza de aprobaciones y persistencia transaccional (ACID).
3. **Capa de Orquestación (n8n Engine)**: Recibe solicitudes de despacho asíncrono vía *webhooks* autenticados mediante cabecera criptográfica de secreto compartido (`x-jml-api-key`). Implementa la ejecución distribuida de tareas y llamadas de retorno (*callbacks*) REST para confirmar la finalización.
4. **Capa de Conectores IAM (Patrón Adapter Stateful)**: Los adaptadores para Microsoft Entra ID, Active Directory y Google Workspace mantienen sincronía en memoria y base de datos relacional (`_sync_from_db()`), ejecutando validaciones de sondeo activo (*probe*) para materializar los principios de Zero Trust.

---

## Figura 2: Distribución Empírica de Latencias de Orquestación por Tipo de Evento JML

- **Archivo**: `figuras/fig2_distribucion_latencias_boxplots.png`
- **Dimensiones**: $4800 \times 3300 \text{ px}$ (600 DPI nativo)

```
[Ver figura en: figuras/fig2_distribucion_latencias_boxplots.png]
```

### Formulación Matemática y Análisis
Los diagramas de caja y bigotes (*boxplots*) representan la dispersión no paramétrica de la latencia de respuesta para cada una de las subcohortes experimentales:

- **Mediana Observada**:
  - JOINER ($N=40$): $\tilde{x} = 0.3246 \text{ s}$
  - MOVER ($N=30$): $\tilde{x} = 0.3221 \text{ s}$
  - LEAVER ($N=30$): $\tilde{x} = 0.2600 \text{ s}$
  - GLOBAL ($N=100$): $\tilde{x} = 0.2897 \text{ s}$

- **Límites de los Bigotes de Tukey**:
  $$\text{Límite Inferior} = \max(t_{\min}, Q_1 - 1.5 \cdot \text{IQR})$$
  $$\text{Límite Superior} = \min(t_{\max}, Q_3 + 1.5 \cdot \text{IQR})$$

### Interpretación Científica
La fase LEAVER presenta la menor variabilidad intercuartílica ($\text{IQR} = 0.0892 \text{ s}$) y la latencia mediana más baja, confirmando que la revocación de privilegios e invalidación de credenciales se optimiza al ejecutar llamadas de inhabilitación concurrentes sin necesidad de calcular complejas matrices de herencia de permisos.

---

## Figura 3: Telemetría de Latencia en Tiempo Real para los 100 Eventos Experimentales

- **Archivo**: `figuras/fig3_rendimiento_temporal_eventos.png`
- **Dimensiones**: $6000 \times 3000 \text{ px}$ (600 DPI nativo)

```
[Ver figura en: figuras/fig3_rendimiento_temporal_eventos.png]
```

### Formulación y Telemetría
La Figura 3 traza la serie de tiempo para los 100 eventos procesados consecutivamente por el banco de pruebas, clasificados mediante códigos cromáticos por tipología de evento:

- **Media Móvil Ponderada** (Ventana deslizante $k=5$):
  $$\bar{t}_{\text{roll}}(i) = \frac{1}{k} \sum_{j=i-k+1}^{i} t_j$$
- **Media Muestral Global**: $\bar{t} = 0.3631 \text{ s}$ (marcada con línea punteada de referencia).

### Interpretación Científica
El sistema demuestra una alta estabilidad operacional sin degradación temporal acumulada (*no memory leaks or thread exhaustion*). El evento atípico observado en el evento secuencial 43 ($t = 1.7203 \text{ s}$) corresponde a la primera llamada de cálculo diferencial con inicialización de catálogo en la subcohorte MOVER, tras lo cual la latencia converge a valores inferiores a $0.5 \text{ s}$.

---

## Figura 4: Dinámica Diferencial de Concesión y Revocación de Privilegios (PoLP)

- **Archivo**: `figuras/fig4_matriz_confusion_permisos_mover.png`
- **Dimensiones**: $4800 \times 3000 \text{ px}$ (600 DPI nativo)

```
[Ver figura en: figuras/fig4_matriz_confusion_permisos_mover.png]
```

### Formulación Matemática de Conjuntos
La dinámica de privilegios se modela formalmente mediante álgebra de conjuntos finitos:

- En **JOINER**:
  $$\Delta_{\text{grant}} = P_{\text{target}}, \quad \Delta_{\text{revoke}} = \emptyset \quad (\text{Total otorgados: } 123)$$
- En **MOVER**:
  $$\Delta_{\text{grant}} = P_{\text{target}} \setminus P_{\text{current}} \quad (\text{Total otorgados: } 7)$$
  $$\Delta_{\text{revoke}} = P_{\text{current}} \setminus P_{\text{target}} \quad (\text{Total revocados: } 3)$$
- En **LEAVER**:
  $$\Delta_{\text{grant}} = \emptyset, \quad \Delta_{\text{revoke}} = P_{\text{current}} \quad (\text{Cuentas suspendidas: } 90)$$

### Interpretación Científica
Esta figura proporciona la evidencia empírica directa del cumplimiento del **Principio de Mínimo Privilegio (PoLP)** y del control ISO 27001 **A.5.18**. Durante las transiciones MOVER, el sistema no acumula privilegios pasados, sino que retira activamente los 3 entitlements huérfanos generados por la transición entre áreas dispares (Tecnología $\rightarrow$ Ciberseguridad / Operaciones).

---

## Figura 5: Comparativa de Tiempos de Aprovisionamiento: Operación Manual vs. Automatizada

- **Archivo**: `figuras/fig5_comparativa_ahorro_tiempo_manual_vs_auto.png`
- **Dimensiones**: $6000 \times 2880 \text{ px}$ (600 DPI nativo, panel dual)

```
[Ver figura en: figuras/fig5_comparativa_ahorro_tiempo_manual_vs_auto.png]
```

### Parámetros y Análisis Comparativo
El panel dual contrasta:
- **Panel A (Operación Manual Tradicional)**: Medido en **Horas** de resolución de tickets por analistas de soporte IT según benchmarks de la industria (Joiner: $8.0 \text{ h}$, Mover: $24.0 \text{ h}$, Leaver: $4.0 \text{ h}$).
- **Panel B (Plataforma JML Automatizada)**: Medido en **Segundos** de orquestación end-to-end (Joiner: $0.3938 \text{ s}$, Mover: $0.4042 \text{ s}$, Leaver: $0.2811 \text{ s}$).

### Factor de Ganancia Cuantitativa ($G_t$)
$$G_t(\text{Mover}) = \frac{24 \times 3600 \text{ s}}{0.4042 \text{ s}} \approx 213,755\times$$
La automatización produce una aceleración superior a cinco órdenes de magnitud, reduciendo a cero el tiempo de inactividad del empleado transferido y eliminando la ventana de riesgo de accesos no autorizados post-salida.

---

## Figura 6: Cobertura de Verificación de Controles ISO/IEC 27001:2022 y Resiliencia IAM

- **Archivo**: `figuras/fig6_trazabilidad_auditoria_cobertura.png`
- **Dimensiones**: $5100 \times 3000 \text{ px}$ (600 DPI nativo)

```
[Ver figura en: figuras/fig6_trazabilidad_auditoria_cobertura.png]
```

### Métricas de Cobertura y Cumplimiento
Representa la tasa porcentual de conformidad observada para los pilares de seguridad auditados durante la campaña:
1. **ISO 27001 A.5.15 (Access Control)**: $100.0\%$ (Restricción de endpoints basada en roles y tokens Bearer).
2. **ISO 27001 A.5.16 (Identity Management)**: $100.0\%$ (Ciclo de vida unificado y sin orfandad de cuentas).
3. **ISO 27001 A.5.18 (Access Rights)**: $100.0\%$ (Erradicación completa de accesos residuales).
4. **ISO 27001 A.8.15 (Logging)**: $100.0\%$ (100 de 100 eventos con correlación unívoca y bitácora persistida).
5. **Post-Provisioning Zero Trust Probe**: $100.0\%$ (Confirmación de conector antes del cierre de ejecución).
6. **Idempotencia de Red**: $100.0\%$ (Neutralización de duplicados con reducción de tiempo del $29.06\%$).

