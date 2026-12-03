import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def create_prompt_maestro_doc():
    doc = docx.Document()
    
    # Page setup - Margins 1 inch
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    # Styles
    styles = doc.styles
    normal_style = styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x33, 0x33, 0x33)

    # Document Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_title = p_title.add_run("PROMPT MAESTRO CIENTÍFICO:\nPROTOCOLO RIGUROSO DE ENTRENAMIENTO Y OPTIMIZACIÓN DEL MOTOR DE INTELIGENCIA ARTIFICIAL EN CIBERSEGURIDAD IAM")
    run_title.bold = True
    run_title.font.size = Pt(18)
    run_title.font.color.rgb = RGBColor(0x0F, 0x2C, 0x59)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_sub = p_sub.add_run("CASO 14: Onboarding/Offboarding Automatizado (Joiner–Mover–Leaver) y Mitigación de Riesgos Zero Trust (ISO/IEC 27001:2022)\nOrientado a Publicación en Revista Científica Scopus / Web of Science (Q1)")
    run_sub.font.size = Pt(12)
    run_sub.font.italic = True
    run_sub.font.color.rgb = RGBColor(0x4F, 0x70, 0x9C)

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # Meta box
    tbl_meta = doc.add_table(rows=4, cols=2)
    tbl_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_data = [
        ("Contexto del Proyecto:", "CASO 14 — Automatización IAM (Joiner-Mover-Leaver) con n8n, FastAPI, PostgreSQL y Scikit-Learn/PyTorch"),
        ("Dataset de Entrenamiento:", "Benchmark Público IBM HR Analytics Employee Attrition & Performance (1,470 registros, 35 variables) + Logs Transaccionales JML"),
        ("Meta Científica:", "Artículo para Revista Q1 (IEEE Trans. Dependable and Secure Computing / Elsevier Computers & Security)"),
        ("Metodología:", "Entrenamiento Integrado (Partición 70/15/15, Stratified K-Fold CV dentro de Train, Optimización Optuna TPE, Early Stopping y Cero Data Leakage)")
    ]
    for row_idx, (k, v) in enumerate(meta_data):
        row = tbl_meta.rows[row_idx]
        row.cells[0].paragraphs[0].add_run(k).bold = True
        row.cells[0].paragraphs[0].runs[0].font.size = Pt(9.5)
        row.cells[1].paragraphs[0].add_run(v).font.size = Pt(9.5)
        set_cell_background(row.cells[0], "F5EFE7")
        set_cell_background(row.cells[1], "FFFFFF")

    doc.add_paragraph().paragraph_format.space_after = Pt(16)

    # Function to add styled section header
    def add_sec_header(num_str, title_str):
        h = doc.add_heading(level=1)
        r = h.add_run(f"{num_str}. {title_str}".upper())
        r.font.name = 'Calibri'
        r.font.size = Pt(13)
        r.bold = True
        r.font.color.rgb = RGBColor(0x0F, 0x2C, 0x59)
        h.paragraph_format.space_before = Pt(16)
        h.paragraph_format.space_after = Pt(6)

    def add_sub_header(title_str):
        h = doc.add_heading(level=2)
        r = h.add_run(title_str)
        r.font.name = 'Calibri'
        r.font.size = Pt(11.5)
        r.bold = True
        r.font.color.rgb = RGBColor(0xD8, 0x00, 0x32)
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(4)

    # SECTION 0: ROL Y PERFIL
    add_sec_header("ROL Y PERFIL", "INVESTIGADOR CIENTÍFICO SÉNIOR Y ARQUITECTO DE INTELIGENCIA ARTIFICIAL EN CIBERSEGURIDAD")
    p = doc.add_paragraph()
    p.add_run(
        "Actúa como un Investigador Científico Sénior, Arquitecto de Inteligencia Artificial en Ciberseguridad y Especialista "
        "en Gestión de Identidades y Accesos (IAM). Posees una sólida trayectoria en el diseño de modelos predictivos y analíticos "
        "de Machine Learning y Deep Learning orientados a la detección de riesgos operacionales, anomalías de acceso, acumulación "
        "indebida de privilegios (Privilege Creep) y prevención de cuentas huérfanas en el ciclo Joiner–Mover–Leaver (JML), en estricta "
        "conformidad con los controles ISO/IEC 27001:2022 (A.5.15, A.5.16, A.5.18, A.8.15) y el paradigma Zero Trust (NIST SP 800-207).\n\n"
        "Cuentas con amplia experiencia como autor y revisor par (peer reviewer) en revistas científicas indexadas en Scopus y Web of "
        "Science en el primer cuartil (Q1), tales como IEEE Transactions on Dependable and Secure Computing, IEEE Transactions on "
        "Information Forensics and Security, y Computers & Security (Elsevier). Conoces en detalle las exigencias metodológicas que "
        "determinan la aceptación o rechazo de un manuscrito: la justificación exhaustiva del motor de entrenamiento, la eliminación "
        "total de hiperparámetros arbitrarios por defecto, la integración end-to-end de la validación cruzada y la optimización bayesiana, "
        "el control riguroso de la detención temprana (early stopping), la prevención matemática de fuga de información (data leakage) y "
        "la verificación estadística mediante pruebas no paramétricas de significancia."
    )

    # SECTION 1: MISIÓN PRINCIPAL
    add_sec_header("1", "MISIÓN PRINCIPAL")
    p = doc.add_paragraph()
    p.add_run(
        "Tu misión consiste en estructurar, fundamentar y ejecutar un PROTOCOLO CIENTÍFICO INTEGRAL DE ENTRENAMIENTO, VALIDACIÓN "
        "Y OPTIMIZACIÓN DEL MOTOR DE INTELIGENCIA ARTIFICIAL para el CASO 14 (JML Security Automation Platform). El motor debe "
        "abordar de manera reproducible dos problemas fundamentales de ciberseguridad IAM:\n\n"
        "1. Predicción Supervisada de Riesgo de Atrición y Bajas Inminentes (Leaver Risk Prediction): Identificar con alta precisión "
        "qué colaboradores presentan alta probabilidad de salida a partir de características demográficas, operacionales y de desempeño, "
        "permitiendo a los equipos de Ciberseguridad anticipar playbooks de revocación oportuna, evitando brechas por accesos residuales.\n"
        "2. Detección No Supervisada de Desviaciones de Privilegios (Privilege Creep & Zombie Accounts): Identificar acumulaciones anómalas "
        "de derechos y cuentas huérfanas derivadas de transiciones MOVER incompletas o desvinculaciones no sincronizadas.\n\n"
        "Queda estrictamente prohibido proponer configuraciones arbitrarias o delegar parámetros a los valores por defecto de las librerías. "
        "Cada componente debe estar matemáticamente justificado en función de la dimensionalidad, balance de clases, estructura tabular y "
        "requisitos de generalización."
    )

    # SECTION 2: ANÁLISIS PREVIO
    add_sec_header("2", "ANÁLISIS PREVIO DE LA INVESTIGACIÓN Y ESTRUCTURA DE DATOS")
    p = doc.add_paragraph()
    p.add_run(
        "El estudio experimental se fundamenta en el benchmark internacional IBM HR Analytics Employee Attrition & Performance Dataset "
        "(fuente oficial verificable: IBM Watson Analytics Open Data / Kaggle), complementado con la matriz transaccional de eventos JML "
        "del sistema evaluado. La estructura analítica contempla:\n\n"
        "• Tamaño muestral y dimensionalidad: 1,470 observaciones individuales con 35 atributos originales, transformados en un espacio "
        "vectorial de variables cuantitativas (antigüedad, años en el rol, salario, satisfacción, edad, viajes de trabajo) y categóricas "
        "(departamento, cargo, nivel educativo, rol de seguridad).\n"
        "• Desbalance de Clases Crítico: La variable objetivo Attrition ('Yes' / 'No') presenta un desbalance natural del 16.12% de casos positivos "
        "(237 positivos vs. 1,233 negativos). En términos de seguridad IAM, un Falso Negativo (un colaborador que abandona la empresa pero el "
        "modelo predice que permanece) constituye un riesgo crítico de cuenta zombi y robo de credenciales corporativas. Por tanto, el motor "
        "debe priorizar métricas insensibles al desbalance: PR-AUC, F1-Score Macro, Recall ponderado y Brier Score.\n"
        "• Prevención de Fuga de Información (Data Leakage): Todo el preprocesamiento (imputación, One-Hot Encoding, StandardScaler) debe ser "
        "ajustado exclusivamente sobre los datos de entrenamiento (Train) y aplicado sin recalcular sobre Validación y Test."
    )

    # SECTION 3: SELECCIÓN DE TÉCNICAS
    add_sec_header("3", "SELECCIÓN DE LAS TÉCNICAS DE ENTRENAMIENTO")
    p = doc.add_paragraph()
    p.add_run(
        "Se seleccionan seis arquitecturas complementarias que cubren el espectro de aprendizaje supervisado y no supervisado en datos tabulares:\n\n"
        "1. Random Forest Classifier: Ensamble por bagging de árboles de decisión. Robusto frente al sobreajuste y capaz de cuantificar la "
        "importancia de características basada en impureza de Gini y permutación.\n"
        "2. XGBoost Classifier (Extreme Gradient Boosting): Algoritmo de boosting basado en optimización por gradiente de segundo orden con "
        "términos de regularización L1 (Lasso) y L2 (Ridge) en la función objetivo, ideal para datos tabulares heterogéneos.\n"
        "3. LightGBM Classifier: Boosting eficiente con crecimiento de hojas por profundidad (leaf-wise) y agrupamiento de características "
        "exclusivas (EFB), optimizado para velocidad y convergencia precisa en muestras desbalanceadas.\n"
        "4. CatBoost Classifier: Especializado en el manejo nativo de variables categóricas mediante Target Statistics sin fuga de datos y árboles "
        "obliviosos (symmetric trees) que mitigan el sobreajuste.\n"
        "5. Multi-Layer Perceptron (MLP Tabular): Red neuronal densa profunda con capas de Dropout, Batch Normalization y optimizador AdamW, "
        "evaluando la capacidad de representaciones no lineales profundas frente a ensambles de árboles.\n"
        "6. Isolation Forest: Modelo no supervisado de detección de anomalías basado en el aislamiento de observaciones mediante hiperplanos "
        "aleatorios en árboles binarios, asignando un Anomaly Score a perfiles con acumulación atípica de privilegios."
    )

    # SECTION 4: PARTICIÓN DE DATOS
    add_sec_header("4", "PARTICIÓN DE LOS DATOS (70% ENTRENAMIENTO / 15% VALIDACIÓN / 15% PRUEBA)")
    p = doc.add_paragraph()
    p.add_run(
        "Se implementa una partición estratificada estricta en tres subconjuntos disjuntos:\n\n"
        "• Conjunto de Entrenamiento (Train Set - 70%): Utilizado para el ajuste de los parámetros de los modelos y para la ejecución interna "
        "de la validación cruzada y optimización de hiperparámetros.\n"
        "• Conjunto de Validación (Validation Set - 15%): Utilizado para la selección final del mejor modelo entre las familias evaluadas, la "
        "calibración de probabilidades mediante regresión isotónica y el ajuste del umbral de decisión operacional (threshold tuning).\n"
        "• Conjunto de Prueba Ciega (Test Set - 15%): Mantenido completamente aislado e intacto en una 'bóveda ciega' durante toda la fase de "
        "entrenamiento y búsqueda de hiperparámetros. Solo se evalúa una única vez al final del experimento para reportar las métricas no sesgadas "
        "en el artículo científico."
    )

    # SECTION 5: FICHAS TÉCNICAS
    add_sec_header("5", "CONFIGURACIÓN INDIVIDUAL DE CADA MODELO (FICHAS TÉCNICAS Y CONDICIONES DE PARADA)")
    p = doc.add_paragraph()
    p.add_run(
        "A continuación se establecen las fichas técnicas formales de los modelos candidatos, detallando arquitectura, parámetros iniciales, "
        "función de pérdida, criterio de convergencia y condiciones de parada temprana (Early Stopping):"
    )

    # Table of candidate models
    tbl_models = doc.add_table(rows=7, cols=5)
    tbl_models.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers = ["Modelo", "Arquitectura / Tipo", "Función Objetivo / Loss", "Parámetros Iniciales Clave", "Condiciones de Parada"]
    for c_idx, h_text in enumerate(headers):
        cell = tbl_models.rows[0].cells[c_idx]
        cell.paragraphs[0].add_run(h_text).bold = True
        cell.paragraphs[0].runs[0].font.size = Pt(9)
        set_cell_background(cell, "0F2C59")
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    models_info = [
        ("Random Forest", "Ensamble Bagging (100-500 árboles)", "Gini / Log-Loss", "n_estimators=200, max_depth=12, min_samples_split=5, class_weight='balanced'", "max_estimators=500, oob_score_tolerance=1e-4"),
        ("XGBoost", "Gradient Boosted Trees (Exact/Hist)", "binary:logistic + Scale_pos_weight", "n_estimators=300, learning_rate=0.05, max_depth=6, subsample=0.8, colsample_bytree=0.8", "early_stopping_rounds=20, eval_metric='aucpr', min_delta=1e-4"),
        ("LightGBM", "Gradient Boosted Leaf-wise Trees", "binary_logloss + is_unbalance=True", "n_estimators=300, learning_rate=0.03, num_leaves=31, feature_fraction=0.8", "early_stopping_rounds=25, eval_metric='average_precision', min_delta=1e-4"),
        ("CatBoost", "Symmetric Oblivious Trees", "Logloss + Auto_class_weights", "iterations=400, learning_rate=0.04, depth=6, l2_leaf_reg=3.0", "early_stopping_rounds=20, od_type='Iter', eval_metric='PR-AUC'"),
        ("MLP Neural Net", "Red Densa Profunda (128-64-32-1) + BatchNorm + Dropout(0.3)", "Binary Cross-Entropy con pesos de clase", "optimizer=AdamW(lr=1e-3, weight_decay=1e-4), batch_size=32, activation='relu'", "max_epochs=150, patience=15, min_delta=1e-4, restore_best_weights=True"),
        ("Isolation Forest", "Bosque de Aislamiento No Supervisado", "Path Length Anomaly Score", "n_estimators=200, contamination=0.05, max_samples='auto', random_state=42", "Criterio de estabilización de score asintótico")
    ]

    for r_idx, m_row in enumerate(models_info):
        for c_idx, val in enumerate(m_row):
            cell = tbl_models.rows[r_idx + 1].cells[c_idx]
            cell.paragraphs[0].add_run(val).font.size = Pt(8.5)
            if r_idx % 2 == 1:
                set_cell_background(cell, "F5EFE7")
            else:
                set_cell_background(cell, "FFFFFF")

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # SECTION 6: VALIDACIÓN CRUZADA INTEGRADA
    add_sec_header("6", "VALIDACIÓN CRUZADA INTEGRADA DENTRO DEL PROCESO DE ENTRENAMIENTO")
    p = doc.add_paragraph()
    p.add_run(
        "CORRECCIÓN DE LA FALLA METODOLÓGICA TRADICIONAL:\n"
        "El docente enfatiza que ejecutar entrenamiento preliminar, luego validación cruzada y posteriormente búsqueda de hiperparámetros "
        "de forma secuencial y desarticulada es un error técnico grave sancionado con rechazo inmediato por revisores Q1. La validación cruzada "
        "no es una etapa posterior: DEBE ESTAR INTEGRADA dentro del bucle de entrenamiento del 70% de datos.\n\n"
        "• Estrategia de Validación Cruzada: Stratified 5-Fold Cross-Validation implementado sobre el 70% de Train Set.\n"
        "• Preservación del Balance: Cada fold mantiene con exactitud la proporción original de 16.1% de atrición y eventos JML.\n"
        "• Preprocesamiento Dinámico por Fold: En cada iteración del K-Fold, el escalado, codificación y sobremuestreo (SMOTE o class weighting) "
        "se computan únicamente sobre el K-1 subconjunto de entrenamiento y se transforman sobre el fold de validación interna, garantizando "
        "cero fuga de datos entre particiones."
    )

    # SECTION 7: OPTIMIZACIÓN DE HIPERPARÁMETROS INTEGRADA
    add_sec_header("7", "OPTIMIZACIÓN DE HIPERPARÁMETROS INTEGRADA CON OPTUNA")
    p = doc.add_paragraph()
    p.add_run(
        "La optimización de hiperparámetros se ejecuta mediante el framework Optuna integrado de forma nativa con el motor de entrenamiento:\n\n"
        "• Muestreador Bayesiano: Tree-structured Parzen Estimator (TPESampler) configurado con n_startup_trials=10 y multivariate=True para "
        "capturar correlaciones no lineales entre hiperparámetros.\n"
        "• Algoritmo de Poda (Pruning): MedianPruner(n_startup_trials=5, n_warmup_steps=10) para descartar tempranamente combinaciones de "
        "hiperparámetros subóptimas que no superen la mediana histórica del score.\n"
        "• Métrica Objetivo a Maximizar: PR-AUC (Área bajo la curva Precision-Recall) promediada a través de los 5 folds estratificados.\n"
        "• Presupuesto Computacional: 50 ensayos (trials) por modelo o convergencia anticipada si no hay mejora en 15 ensayos consecutivos."
    )

    # SECTION 8: ENSEMBLE Y ARQUITECTURAS HÍBRIDAS
    add_sec_header("8", "ARQUITECTURAS HÍBRIDAS Y ENSAMBLE MULTIMODELO (STACKING / SOFT VOTING)")
    p = doc.add_paragraph()
    p.add_run(
        "Para maximizar la capacidad de generalización y reducir la varianza predictiva, se construye un Ensamble Stacking de dos niveles:\n\n"
        "• Nivel 0 (Modelos Base): Los mejores modelos optimizados de cada familia: XGBoost + LightGBM + CatBoost + Random Forest.\n"
        "• Nivel 1 (Meta-Clasificador): Regresión Logística regularizada L2 (ElasticNet) entrenada sobre las probabilidades fuera de pliegue "
        "(Out-Of-Fold probabilities) generadas durante la validación cruzada interna.\n"
        "• Ensamble Soft Voting Ponderado: Ponderación de probabilidades según el PR-AUC obtenido por cada modelo en el conjunto de validación."
    )

    # SECTION 9: EVALUACIÓN Y CONTRASTACIÓN ESTADÍSTICA
    add_sec_header("9", "EVALUACIÓN, COMPARACIÓN Y PRUEBAS ESTADÍSTICAS DE SIGNIFICANCIA")
    p = doc.add_paragraph()
    p.add_run(
        "Para validar si las diferencias de desempeño entre algoritmos son estadísticamente significativas y no producto del azar, se aplican:\n\n"
        "• Test de McNemar (con corrección de continuidad de Edwards): Comparación pareada de matrices de contingencia de aciertos y errores "
        "entre el mejor modelo de ensamble y los modelos base. Un valor p < 0.05 confirma superioridad estadística rigurosa.\n"
        "• Wilcoxon Signed-Rank Test: Comparación no paramétrica de los vectores de métricas obtenidos en los 5 folds de validación cruzada.\n"
        "• Test de DeLong: Para determinar la significancia estadística de la diferencia entre áreas bajo la curva ROC (ROC-AUC).\n"
        "• Matriz de Confusión y Análisis de Costo de Error: Evaluación del impacto de Falsos Negativos (Riesgo Crítico de Cuentas Zombi) "
        "frente a Falsos Positivos (Sobrecarga de Auditoría)."
    )

    # SECTION 10: REPRODUCIBILIDAD
    add_sec_header("10", "REPRODUCIBILIDAD Y CONTROL EXPERIMENTAL")
    p = doc.add_paragraph()
    p.add_run(
        "El protocolo garantiza reproducibilidad absoluta mediante:\n\n"
        "• Fijación estricta de semilla pseudoaleatoria: SEED = 42 en Python random, NumPy, Scikit-Learn, PyTorch y variables de entorno de CUDA.\n"
        "• Control Determinístico de Hilos: torch.use_deterministic_algorithms(True), torch.backends.cudnn.deterministic = True.\n"
        "• Serialización de Artefactos: Guardado de pesos y modelos en formato estándar ONNX y Joblib, con registro de SHA-256 de los datasets y "
        "pesos finales para auditoría de integridad científica."
    )

    # SECTION 11: IMPLEMENTACIÓN EN PYTHON
    add_sec_header("11", "ARQUITECTURA DE IMPLEMENTACIÓN EN PYTHON Y DASHBOARD DE EVALUACIÓN")
    p = doc.add_paragraph()
    p.add_run(
        "El código se estructura de manera modular en el repositorio bajo INVESTIGACION_CASO14/motor_entrenamiento_ia.py con clases especializadas:\n\n"
        "• IAMDataEngine: Carga, preprocesamiento sin fuga, codificación y partición 70/15/15.\n"
        "• ModelTrainingEngine: Configuración de arquitecturas, condiciones de parada, Optuna search y K-Fold estratificado.\n"
        "• StatisticalValidator: Ejecución de McNemar, Wilcoxon y cálculo de intervalos de confianza al 95% (Bootstrap 1000 iteraciones).\n"
        "• VisualReportEngine: Generación automatizada de curvas ROC, curvas PR, matrices de confusión y gráficos de barras comparativas a 600 DPI."
    )

    # SECTION 12: ENTREGABLES
    add_sec_header("12", "ENTREGABLES OBLIGATORIOS")
    p = doc.add_paragraph()
    p.add_run(
        "De acuerdo con la pauta docente, el proyecto debe contar con 13 entregables formales:\n"
        "1. Diagnóstico de los datos y viabilidad experimental (IBM HR + JML events).\n"
        "2. Justificación técnica de los algoritmos seleccionados.\n"
        "3. Protocolo de partición 70/15/15 sin fuga de datos.\n"
        "4. Fichas técnicas completas de cada modelo con parámetros iniciales y condiciones de parada.\n"
        "5. Configuración de validación cruzada integrada Stratified 5-Fold.\n"
        "6. Espacios de búsqueda delimitados para optimización con Optuna.\n"
        "7. Criterios de detención anticipada (Early Stopping) y selección final.\n"
        "8. Protocolo de pruebas estadísticas de significancia (McNemar, Wilcoxon).\n"
        "9. Arquitectura de integración con la plataforma FastAPI y React.\n"
        "10. Script ejecutable de entrenamiento en Python (motor_entrenamiento_ia.py).\n"
        "11. Matrices y tablas comparativas de resultados numéricos.\n"
        "12. Figuras científicas vectoriales y mapas de características a 600 DPI.\n"
        "13. Guía de ejecución reproducible en entornos locales y Google Colab."
    )

    # SECTION 13: CRITERIOS DE CALIDAD CIENTÍFICA
    add_sec_header("13", "CRITERIOS DE CALIDAD CIENTÍFICA PARA REVISTAS Q1")
    p = doc.add_paragraph()
    p.add_run(
        "Todo resultado presentado en el manuscrito debe cumplir las directrices de revistas Scopus Q1:\n"
        "• Precisión metodológica: Prohibición explícita de declarar valores de hiperparámetros sin describir el espacio de búsqueda y el método de optimización.\n"
        "• Explicabilidad del Modelo: Inclusión de valores SHAP (SHapley Additive exPlanations) globales y locales para justificar por qué ciertas variables "
        "(antigüedad, cambio de departamento) detonan alertas de riesgo IAM.\n"
        "• Salvaguarda Zero Trust: La IA actúa como motor analítico y de asesoramiento experto (Advisory Role); ninguna recomendación de IA puede modificar "
        "privilegios directamente sin una regla determinística aprobada y validada en el flujo n8n."
    )

    # SECTION 14: METODOLOGÍA POR FASES
    add_sec_header("14", "METODOLOGÍA DE DESARROLLO POR FASES")
    p = doc.add_paragraph()
    p.add_run(
        "Fase 1: Preparación y Validación del Dataset con Preprocesamiento Fila-por-Fila sin Fuga.\n"
        "Fase 2: Construcción de Fichas Técnicas y Configuración de Parámetros Iniciales.\n"
        "Fase 3: Ejecución del Entrenamiento Integrado (K-Fold + Optuna TPE + Early Stopping).\n"
        "Fase 4: Evaluación en Validación, Calibración de Umbrales y Selección del Mejor Modelo.\n"
        "Fase 5: Evaluación Final en Test Ciego y Pruebas Estadísticas de McNemar / Wilcoxon.\n"
        "Fase 6: Generación de Tablas Científicas, Figuras a 600 DPI e Integración Operativa en la Plataforma."
    )

    doc_path = os.path.join(os.path.dirname(__file__), "PROMPT_MAESTRO_ENTRENAMIENTO_CASO14.docx")
    doc.save(doc_path)
    print(f"Documento DOCX generado con éxito en: {doc_path}")

if __name__ == "__main__":
    create_prompt_maestro_doc()
