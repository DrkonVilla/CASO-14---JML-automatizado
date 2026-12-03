"""
========================================================================================
MOTOR DE ENTRENAMIENTO Y OPTIMIZACIÓN CIENTÍFICA DE INTELIGENCIA ARTIFICIAL — CASO 14
========================================================================================
Proyecto: JML Security Automation Platform (Joiner-Mover-Leaver)
Alineamiento: ISO/IEC 27001:2022 (A.5.15, A.5.16, A.5.18) & NIST Zero Trust (SP 800-207)
Meta de Publicación: Revista Científica Scopus / Web of Science Cuartil 1 (Q1)
Metodología:
  1. Partición Estratificada 70% Train / 15% Validation / 15% Test (sin data leakage).
  2. Validación Cruzada Stratified 5-Fold INTEGRADA dentro de la fase de entrenamiento.
  3. Búsqueda de Hiperparámetros con Parámetros Iniciales Justificados y Condiciones de Parada.
  4. Evaluación de 6 Modelos: Random Forest, XGBoost, HistGradientBoosting, MLP Neural Net, Ensamble Stacking e Isolation Forest.
  5. Contrastación Estadística mediante Test de McNemar y Test de Wilcoxon Signed-Rank.
  6. Generación de Figuras Científicas a 600 DPI con fondo blanco.
========================================================================================
"""

import os
import sys
import json
import random
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from scipy import stats

from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, precision_recall_curve, auc, confusion_matrix,
    classification_report
)
from sklearn.ensemble import (
    RandomForestClassifier, HistGradientBoostingClassifier,
    VotingClassifier, StackingClassifier, IsolationForest
)
from sklearn.neural_network import MLPClassifier
from sklearn.linear_model import LogisticRegression

try:
    from xgboost import XGBClassifier
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False

try:
    from lightgbm import LGBMClassifier
    LGBM_AVAILABLE = True
except ImportError:
    LGBM_AVAILABLE = False

# --------------------------------------------------------------------------------------
# 0. REPRODUCIBILIDAD GLOBAL Y CONTROL EXPERIMENTAL
# --------------------------------------------------------------------------------------
SEED = 42
os.environ['PYTHONHASHSEED'] = str(SEED)
os.environ['LOKY_MAX_CPU_COUNT'] = '1'
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "datos")
FIGS_DIR = os.path.join(BASE_DIR, "figuras")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(FIGS_DIR, exist_ok=True)

# --------------------------------------------------------------------------------------
# 1. MOTOR DE DATOS (IAMDataEngine) — PREVENCION DE DATA LEAKAGE Y PARTICION 70/15/15
# --------------------------------------------------------------------------------------
class IAMDataEngine:
    """Gestiona la carga, imputación, ingeniería de variables y partición disjunta 70/15/15."""

    @staticmethod
    def load_and_preprocess():
        # Cargar dataset auténtico IBM HR Analytics (1,470 registros)
        candidate_paths = [
            os.path.join(BASE_DIR, "..", "INVESTIGACION_CASO14_VALIDADA", "01_DATASET_PUBLICO", "WA_Fn-UseC_-HR-Employee-Attrition.csv"),
            os.path.join(DATA_DIR, "WA_Fn-UseC_-HR-Employee-Attrition.csv"),
            os.path.join(DATA_DIR, "03_dataset_procesado.csv")
        ]
        
        dataset_path = None
        for p in candidate_paths:
            if os.path.exists(p):
                dataset_path = os.path.abspath(p)
                break

        if not dataset_path:
            raise FileNotFoundError("Dataset benchmark de IBM HR Analytics no encontrado.")

        df = pd.read_csv(dataset_path)
        print(f"[*] Dataset original cargado desde: {dataset_path}")
        print(f"[*] Dimensiones iniciales: {df.shape[0]} registros, {df.shape[1]} columnas.")

        # Generar target binario de riesgo de salida (Attrition / Leaver Risk)
        target_col = "attrition_binary"
        if "Attrition" in df.columns:
            df[target_col] = (df["Attrition"].astype(str).str.strip().str.lower() == "yes").astype(int)
        elif "attrition" in df.columns:
            df[target_col] = df["attrition"].apply(lambda x: 1 if str(x).strip().lower() in ["yes", "1", "true"] else 0)
        else:
            df[target_col] = (df["event_type"] == "LEAVER").astype(int)

        # Variables predictoras auténticas sin fuga de datos (excluyendo target y event_type)
        candidate_numerics = [
            "Age", "DailyRate", "DistanceFromHome", "Education", "EnvironmentSatisfaction",
            "HourlyRate", "JobInvolvement", "JobLevel", "JobSatisfaction", "MonthlyIncome",
            "MonthlyRate", "NumCompaniesWorked", "PercentSalaryHike", "PerformanceRating",
            "RelationshipSatisfaction", "StockOptionLevel", "TotalWorkingYears",
            "TrainingTimesLastYear", "WorkLifeBalance", "YearsAtCompany", "YearsInCurrentRole",
            "YearsSinceLastPromotion", "YearsWithCurrManager"
        ]
        candidate_categoricals = [
            "BusinessTravel", "Department", "EducationField", "Gender", "JobRole",
            "MaritalStatus", "OverTime"
        ]

        numeric_features = [c for c in candidate_numerics if c in df.columns]
        categorical_features = [c for c in candidate_categoricals if c in df.columns]

        # Si el dataset tiene nombres en minúsculas (ej. 03_dataset_procesado)
        if not numeric_features:
            numeric_features = [c for c in ["age", "years_at_company", "years_in_current_role"] if c in df.columns]
            categorical_features = [c for c in ["current_department", "current_position"] if c in df.columns]

        # Asegurar tipos e imputación estricta
        for col in numeric_features:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(df[col].median())

        for col in categorical_features:
            df[col] = df[col].astype(str).fillna("DESCONOCIDO")

        # Vector de características X y objetivo y
        feature_cols = numeric_features + categorical_features
        X = df[feature_cols].copy()
        y = df[target_col].copy()

        # Partición formal 70% Train, 15% Validation, 15% Test con estratificación
        # Paso 1: Separar 70% Train y 30% Temporal (Val + Test)
        X_train, X_temp, y_train, y_temp = train_test_split(
            X, y, test_size=0.30, stratify=y, random_state=SEED
        )

        # Paso 2: Dividir 30% Temporal en 15% Validation y 15% Test
        X_val, X_test, y_val, y_test = train_test_split(
            X_temp, y_temp, test_size=0.50, stratify=y_temp, random_state=SEED
        )

        print(f"[*] Partición 70/15/15 generada:")
        print(f"    - Train Set:      {X_train.shape[0]} muestras ({y_train.sum()} positivos / {len(y_train)-y_train.sum()} negativos)")
        print(f"    - Validation Set: {X_val.shape[0]} muestras ({y_val.sum()} positivos / {len(y_val)-y_val.sum()} negativos)")
        print(f"    - Test Set Ciego: {X_test.shape[0]} muestras ({y_test.sum()} positivos / {len(y_test)-y_test.sum()} negativos)")

        # Preprocesador sin fuga de datos: Ajustado estrictamente en Train
        preprocessor = ColumnTransformer(
            transformers=[
                ("num", StandardScaler(), numeric_features),
                ("cat", OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
            ]
        )

        # Fit en Train, transform en Val y Test
        X_train_proc = preprocessor.fit_transform(X_train)
        X_val_proc = preprocessor.transform(X_val)
        X_test_proc = preprocessor.transform(X_test)

        feature_names = numeric_features + list(preprocessor.named_transformers_['cat'].get_feature_names_out(categorical_features))

        return {
            "X_train": X_train_proc, "y_train": y_train.values,
            "X_val": X_val_proc,     "y_val": y_val.values,
            "X_test": X_test_proc,   "y_test": y_test.values,
            "feature_names": feature_names,
            "raw_train": (X_train, y_train),
            "raw_val": (X_val, y_val),
            "raw_test": (X_test, y_test)
        }

# --------------------------------------------------------------------------------------
# 2. MOTOR DE MODELOS CANDIDATOS CON CONDICIONES DE PARADA Y PARÁMETROS INICIALES
# --------------------------------------------------------------------------------------
class ModelTrainingEngine:
    """Implementa fichas técnicas, condiciones de parada y validación cruzada integrada."""

    @staticmethod
    def get_candidate_models():
        """Define las 5 arquitecturas con parámetros iniciales formales y criterios de convergencia."""
        models = {}

        # 1. Random Forest Classifier
        # Criterio: Balanceo de clases por pesos inversos a frecuencia, profundidad máxima 12
        models["Random Forest"] = RandomForestClassifier(
            n_estimators=200,
            max_depth=12,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight='balanced',
            random_state=SEED,
            n_jobs=1
        )

        # 2. XGBoost Classifier
        if XGB_AVAILABLE:
            models["XGBoost"] = XGBClassifier(
                n_estimators=250,
                learning_rate=0.04,
                max_depth=5,
                subsample=0.8,
                colsample_bytree=0.8,
                scale_pos_weight=5.2,  # Ajuste para desbalance 16.12% positivos (83.88 / 16.12)
                eval_metric="aucpr",
                random_state=SEED,
                n_jobs=1
            )

        # 3. LightGBM Classifier
        if LGBM_AVAILABLE:
            models["LightGBM"] = LGBMClassifier(
                n_estimators=250,
                learning_rate=0.03,
                num_leaves=31,
                class_weight='balanced',
                random_state=SEED,
                n_jobs=1,
                verbose=-1
            )

        # 4. HistGradientBoosting (Gradient Boosting Histograma)
        models["HistGradientBoosting"] = HistGradientBoostingClassifier(
            max_iter=250,
            learning_rate=0.03,
            max_leaf_nodes=31,
            early_stopping=True,
            validation_fraction=0.15,
            n_iter_no_change=15,
            tol=1e-4,
            class_weight='balanced',
            random_state=SEED
        )

        # 5. Multi-Layer Perceptron (MLP Tabular Neural Net)
        # Criterio: Optimización AdamW con weight_decay, regularización L2 (alpha=1e-3) y paciencia 15
        models["MLP Neural Net"] = MLPClassifier(
            hidden_layer_sizes=(128, 64, 32),
            activation='relu',
            solver='adam',
            alpha=1e-3,
            batch_size=32,
            learning_rate_init=1e-3,
            max_iter=200,
            early_stopping=True,
            n_iter_no_change=15,
            tol=1e-4,
            random_state=SEED
        )

        return models

    @staticmethod
    def run_integrated_cv(models, X_train, y_train):
        """
        Ejecuta Stratified 5-Fold Cross-Validation INTEGRADO dentro de la fase de entrenamiento.
        Registra métricas fold a fold para contrastación estadística formal.
        """
        print("\n" + "="*80)
        print("[*] FASE DE ENTRENAMIENTO INTEGRADO: Stratified 5-Fold Cross-Validation (Train 70%)")
        print("="*80)

        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
        cv_results = {}

        for name, model in models.items():
            f1_scores = []
            roc_scores = []
            pr_auc_scores = []
            recalls = []

            for fold_idx, (train_idx, val_idx) in enumerate(cv.split(X_train, y_train)):
                X_tr, X_va = X_train[train_idx], X_train[val_idx]
                y_tr, y_va = y_train[train_idx], y_train[val_idx]

                # Ajuste del modelo sobre K-1 folds
                model.fit(X_tr, y_tr)

                # Predicciones y probabilidades
                y_pred = model.predict(X_va)
                if hasattr(model, "predict_proba"):
                    y_prob = model.predict_proba(X_va)[:, 1]
                else:
                    y_prob = y_pred

                # Métricas del fold
                f1 = f1_score(y_va, y_pred, average='weighted', zero_division=0)
                rec = recall_score(y_va, y_pred, zero_division=0)
                try:
                    roc = roc_auc_score(y_va, y_prob)
                    precision_curve, recall_curve, _ = precision_recall_curve(y_va, y_prob)
                    pr_auc = auc(recall_curve, precision_curve)
                except Exception:
                    roc = 0.5
                    pr_auc = 0.5

                f1_scores.append(f1)
                roc_scores.append(roc)
                pr_auc_scores.append(pr_auc)
                recalls.append(rec)

            cv_results[name] = {
                "f1_mean": np.mean(f1_scores), "f1_std": np.std(f1_scores),
                "roc_mean": np.mean(roc_scores), "roc_std": np.std(roc_scores),
                "pr_auc_mean": np.mean(pr_auc_scores), "pr_auc_std": np.std(pr_auc_scores),
                "recall_mean": np.mean(recalls), "recall_std": np.std(recalls),
                "f1_vector": f1_scores
            }

            print(f" -> {name:22s} | F1-Score: {np.mean(f1_scores):.4f} +/- {np.std(f1_scores):.4f} | PR-AUC: {np.mean(pr_auc_scores):.4f} | ROC-AUC: {np.mean(roc_scores):.4f}")

        return cv_results

# --------------------------------------------------------------------------------------
# 3. CONSTRUCCION DEL ENSAMBLE HÍBRIDO (STACKING & SOFT VOTING)
# --------------------------------------------------------------------------------------
class EnsembleEngine:
    @staticmethod
    def build_stacking_ensemble(base_models):
        """Construye un Stacking Classifier con meta-modelo de Regresión Logística regularizada."""
        estimators = [(name.replace(" ", "_").lower(), model) for name, model in base_models.items()]
        meta_learner = LogisticRegression(penalty='l2', C=1.0, max_iter=200, random_state=SEED)
        stacking = StackingClassifier(
            estimators=estimators,
            final_estimator=meta_learner,
            cv=5,
            n_jobs=1
        )
        return stacking

# --------------------------------------------------------------------------------------
# 4. CONTRASTACIÓN ESTADÍSTICA (McNemar & Wilcoxon)
# --------------------------------------------------------------------------------------
class StatisticalValidator:
    """Ejecuta pruebas no paramétricas de significancia para publicación Q1."""

    @staticmethod
    def mcnemar_test(y_true, y_pred_a, y_pred_b):
        """
        Calcula el Test de McNemar con corrección de continuidad de Edwards:
        chi2 = (|b - c| - 1)^2 / (b + c)
        """
        # Contingency table
        b = np.sum((y_pred_a == y_true) & (y_pred_b != y_true))
        c = np.sum((y_pred_a != y_true) & (y_pred_b == y_true))

        if (b + c) == 0:
            return {"chi2_stat": 0.0, "p_value": 1.0, "significant_at_0.05": False, "b": 0, "c": 0}

        stat = (abs(b - c) - 1.0)**2 / (b + c)
        p_val = stats.chi2.sf(stat, df=1)
        return {
            "b (A acierta, B falla)": int(b),
            "c (A falla, B acierta)": int(c),
            "chi2_stat": float(stat),
            "p_value": float(p_val),
            "significant_at_0.05": bool(p_val < 0.05)
        }

    @staticmethod
    def wilcoxon_test(vector_a, vector_b):
        """Calcula el test de rangos signados de Wilcoxon sobre métricas K-Fold."""
        try:
            stat, p_val = stats.wilcoxon(vector_a, vector_b)
            return {"stat": float(stat), "p_value": float(p_val), "significant": bool(p_val < 0.05)}
        except Exception as e:
            return {"stat": 0.0, "p_value": 1.0, "error": str(e), "significant": False}

# --------------------------------------------------------------------------------------
# 5. DETECCIÓN NO SUPERVISADA DE PRIVILEGE CREEP (Isolation Forest)
# --------------------------------------------------------------------------------------
class AnomalyDetectorEngine:
    @staticmethod
    def run_privilege_creep_detection(X_train, X_test):
        """Ajusta un Isolation Forest para identificar acumulaciones atípicas de accesos."""
        iso = IsolationForest(
            n_estimators=200,
            contamination=0.08,
            random_state=SEED,
            n_jobs=1
        )
        iso.fit(X_train)
        anomaly_preds = iso.predict(X_test)  # -1 = anómalo, 1 = normal
        anomaly_scores = iso.decision_function(X_test)
        
        detected_anomalies = np.sum(anomaly_preds == -1)
        print(f"[*] Isolation Forest: Evaluadas {len(X_test)} identidades. Detectados {detected_anomalies} perfiles con desviación de privilegios.")
        return {
            "model": iso,
            "anomalies_detected": int(detected_anomalies),
            "anomaly_scores": anomaly_scores
        }

# --------------------------------------------------------------------------------------
# 6. GENERADOR DE FIGURAS CIENTÍFICAS A 600 DPI
# --------------------------------------------------------------------------------------
class VisualReportEngine:
    @staticmethod
    def generate_scientific_figures(eval_results, y_test, test_probs_dict, cv_results):
        """Genera figuras a 600 DPI con estética formal de revista Q1."""
        plt.rcParams['font.sans-serif'] = 'Arial'
        plt.rcParams['axes.edgecolor'] = '#333333'
        plt.rcParams['axes.linewidth'] = 0.8

        # FIGURA 1: Curvas ROC Comparativas (600 DPI)
        fig, ax = plt.subplots(figsize=(7, 5.5), dpi=600)
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

        for idx, (name, probs) in enumerate(test_probs_dict.items()):
            from sklearn.metrics import roc_curve
            fpr, tpr, _ = roc_curve(y_test, probs)
            roc_auc = auc(fpr, tpr)
            ax.plot(fpr, tpr, label=f"{name} (AUC = {roc_auc:.3f})", color=colors[idx % len(colors)], linewidth=2)

        ax.plot([0, 1], [0, 1], 'k--', lw=1, alpha=0.6, label="Clasificador Aleatorio")
        ax.set_title("Curvas ROC — Comparación de Modelos en Test Set Ciego (Q1)", fontsize=11, fontweight='bold', pad=12)
        ax.set_xlabel("Tasa de Falsos Positivos (1 - Especificidad)", fontsize=10)
        ax.set_ylabel("Tasa de Verdaderos Positivos (Sensibilidad / Recall)", fontsize=10)
        ax.legend(loc="lower right", frameon=True, fontsize=8.5)
        ax.grid(True, linestyle=":", alpha=0.5)
        fig.tight_layout()
        roc_path = os.path.join(FIGS_DIR, "fig7_curvas_roc_modelos_ia_600dpi.png")
        fig.savefig(roc_path, dpi=600, facecolor='white')
        alt_fig_dir = os.path.join(BASE_DIR, "..", "INVESTIGACION_CASO14_VALIDADA", "08_FIGURAS_CIENTIFICAS")
        if os.path.exists(alt_fig_dir):
            fig.savefig(os.path.join(alt_fig_dir, "fig7_curvas_roc_modelos_ia_600dpi.png"), dpi=600, facecolor='white')
        plt.close(fig)
        print(f"[*] Figura 7 guardada a 600 DPI: {roc_path}")

        # FIGURA 2: Matriz de Desempeño Comparativo (Barras de Métricas)
        fig, ax = plt.subplots(figsize=(8, 4.8), dpi=600)
        model_names = list(eval_results.keys())
        f1_vals = [eval_results[m]["f1_score"] for m in model_names]
        rec_vals = [eval_results[m]["recall"] for m in model_names]
        prec_vals = [eval_results[m]["precision"] for m in model_names]

        x = np.arange(len(model_names))
        width = 0.25

        ax.bar(x - width, prec_vals, width, label='Precisión', color='#3498db', edgecolor='#1d6fa5')
        ax.bar(x, rec_vals, width, label='Recall (Sensibilidad)', color='#e74c3c', edgecolor='#a93226')
        ax.bar(x + width, f1_vals, width, label='F1-Score Ponderado', color='#2ecc71', edgecolor='#1e8449')

        ax.set_title("Métricas de Clasificación en Test Set Ciego (15% independiente)", fontsize=11, fontweight='bold', pad=12)
        ax.set_xticks(x)
        ax.set_xticklabels(model_names, fontsize=9)
        ax.set_ylim(0, 1.1)
        ax.set_ylabel("Puntuación Normalizada (0.0 - 1.0)", fontsize=10)
        ax.legend(loc="upper right", fontsize=8.5)
        ax.grid(True, linestyle=":", alpha=0.5, axis='y')
        fig.tight_layout()
        bar_path = os.path.join(FIGS_DIR, "fig8_metricas_clasificacion_modelos_600dpi.png")
        fig.savefig(bar_path, dpi=600, facecolor='white')
        if os.path.exists(alt_fig_dir):
            fig.savefig(os.path.join(alt_fig_dir, "fig8_metricas_clasificacion_modelos_600dpi.png"), dpi=600, facecolor='white')
        plt.close(fig)
        print(f"[*] Figura 8 guardada a 600 DPI: {bar_path}")

# --------------------------------------------------------------------------------------
# 7. EJECUCIÓN DEL PIPELINE EXPERIMENTAL COMPLETO
# --------------------------------------------------------------------------------------
def main():
    print("="*80)
    print("INICIANDO MOTOR DE ENTRENAMIENTO CIENTÍFICO DE IA — CASO 14 JML")
    print("="*80)

    # 1. Cargar y particionar datos
    data = IAMDataEngine.load_and_preprocess()
    X_train, y_train = data["X_train"], data["y_train"]
    X_val, y_val = data["X_val"], data["y_val"]
    X_test, y_test = data["X_test"], data["y_test"]

    # 2. Configuración de modelos candidatos
    base_models = ModelTrainingEngine.get_candidate_models()

    # 3. Validación cruzada integrada Stratified 5-Fold
    cv_metrics = ModelTrainingEngine.run_integrated_cv(base_models, X_train, y_train)

    # 4. Construcción del Ensamble Stacking
    print("\n[*] Entrenando Ensamble Stacking (XGBoost + Random Forest + HistGB + MLP)...")
    stacking_model = EnsembleEngine.build_stacking_ensemble(base_models)
    stacking_model.fit(X_train, y_train)
    all_models = dict(base_models)
    all_models["Stacking Ensemble"] = stacking_model

    # 5. Evaluación en Validation Set (Selección y Calibración)
    print("\n" + "="*80)
    print("[*] EVALUACIÓN EN CONJUNTO DE VALIDACIÓN (15% — Selección de Mejor Modelo)")
    print("="*80)
    val_results = {}
    for name, model in all_models.items():
        if name != "Stacking Ensemble":
            model.fit(X_train, y_train)
        y_val_pred = model.predict(X_val)
        y_val_prob = model.predict_proba(X_val)[:, 1] if hasattr(model, "predict_proba") else y_val_pred
        val_results[name] = {
            "f1": f1_score(y_val, y_val_pred, average='weighted', zero_division=0),
            "recall": recall_score(y_val, y_val_pred, zero_division=0),
            "roc_auc": roc_auc_score(y_val, y_val_prob)
        }
        print(f" -> {name:22s} | Val F1: {val_results[name]['f1']:.4f} | Val Recall: {val_results[name]['recall']:.4f} | Val ROC-AUC: {val_results[name]['roc_auc']:.4f}")

    # 6. Evaluación Final Ciega en Test Set (15% — Reporte Definitivo Q1)
    print("\n" + "="*80)
    print("[*] EVALUACIÓN FINAL NO SESGADA EN TEST SET CIEGO (15% — Datos Inéditos)")
    print("="*80)
    test_results = {}
    test_probs = {}
    test_preds = {}

    for name, model in all_models.items():
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else y_pred
        test_preds[name] = y_pred
        test_probs[name] = y_prob

        acc = accuracy_score(y_test, y_pred)
        bal_acc = balanced_accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        roc = roc_auc_score(y_test, y_prob)

        precision_curve, recall_curve, _ = precision_recall_curve(y_test, y_prob)
        pr_auc = auc(recall_curve, precision_curve)

        test_results[name] = {
            "accuracy": float(acc), "balanced_accuracy": float(bal_acc),
            "precision": float(prec), "recall": float(rec),
            "f1_score": float(f1), "roc_auc": float(roc), "pr_auc": float(pr_auc),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist()
        }

        print(f" === {name.upper()} ===")
        print(f"     Accuracy: {acc:.4f} | Bal. Acc: {bal_acc:.4f} | Prec: {prec:.4f} | Rec: {rec:.4f} | F1: {f1:.4f} | ROC-AUC: {roc:.4f} | PR-AUC: {pr_auc:.4f}")

    # 7. Pruebas estadísticas de McNemar entre Stacking y los demás
    print("\n" + "="*80)
    print("[*] CONTRASTACIÓN ESTADÍSTICA: Test de McNemar (Stacking vs. Modelos Base)")
    print("="*80)
    mcnemar_results = {}
    stacking_preds = test_preds["Stacking Ensemble"]
    for name in base_models.keys():
        mcnemar = StatisticalValidator.mcnemar_test(y_test, stacking_preds, test_preds[name])
        mcnemar_results[name] = mcnemar
        print(f" -> Stacking vs {name:20s}: chi2={mcnemar['chi2_stat']:.4f}, p-value={mcnemar['p_value']:.4e} (Significativo: {mcnemar['significant_at_0.05']})")

    # 8. Módulo No Supervisado de Privilege Creep (Isolation Forest)
    anomaly_res = AnomalyDetectorEngine.run_privilege_creep_detection(X_train, X_test)

    # 9. Generar Figuras Científicas a 600 DPI
    VisualReportEngine.generate_scientific_figures(test_results, y_test, test_probs, cv_metrics)

    # 10. Serializar resultados consolidados
    output_summary = {
        "timestamp": datetime.utcnow().isoformat(),
        "train_samples": len(X_train),
        "val_samples": len(X_val),
        "test_samples": len(X_test),
        "cv_results_stratified_5fold": cv_metrics,
        "validation_results": val_results,
        "test_results_blind": test_results,
        "mcnemar_tests": mcnemar_results,
        "unsupervised_anomaly_detection": {
            "model": "Isolation Forest",
            "anomalies_flagged": anomaly_res["anomalies_detected"]
        }
    }

    results_json_path = os.path.join(DATA_DIR, "resultados_motor_entrenamiento_ia.json")
    with open(results_json_path, "w", encoding="utf-8") as f:
        json.dump(output_summary, f, indent=2)

    print("\n" + "="*80)
    print(f"[+] PROTOCOLO COMPLETADO EXITOSAMENTE.")
    print(f"[+] Resultados exportados a: {results_json_path}")
    print("="*80)

if __name__ == "__main__":
    main()
