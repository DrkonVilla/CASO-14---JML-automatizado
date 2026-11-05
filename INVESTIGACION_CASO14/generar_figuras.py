"""
Generador de Figuras Científicas de Ultra Alta Resolución (600 DPI)
Diseñado para publicación en Revistas Q1 (IEEE TDSC, Elsevier Computers & Security, JSS).
Plataforma: JML Security Automation (Caso 14).
Revisión: Ajuste tipográfico y de maquetación para eliminar solapamientos y colisiones.
"""

import os
import sys
import tempfile
os.environ["MPLCONFIGDIR"] = tempfile.gettempdir()

import csv
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Configuración de estilo científico riguroso
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
matplotlib.rcParams['font.sans-serif'] = 'DejaVu Sans'
matplotlib.rcParams['font.family'] = 'sans-serif'
matplotlib.rcParams['figure.dpi'] = 600
matplotlib.rcParams['savefig.dpi'] = 600
matplotlib.rcParams['axes.edgecolor'] = '#222222'
matplotlib.rcParams['axes.linewidth'] = 1.0
matplotlib.rcParams['grid.color'] = '#e4e4e4'
matplotlib.rcParams['grid.linestyle'] = '--'
matplotlib.rcParams['grid.alpha'] = 0.8

BASE_DIR = os.path.dirname(__file__)
DATA_CSV = os.path.join(BASE_DIR, "datos", "05_resultados_experimentales.csv")
METRICS_JSON = os.path.join(BASE_DIR, "datos", "metricas_consolidadas.json")
FIG_DIR = os.path.join(BASE_DIR, "figuras")
os.makedirs(FIG_DIR, exist_ok=True)

with open(DATA_CSV, "r", encoding="utf-8") as f:
    records = list(csv.DictReader(f))

with open(METRICS_JSON, "r", encoding="utf-8") as f:
    metrics = json.load(f)

# =============================================================
# FIGURA 1: Arquitectura de Microservicios Orquestados
# =============================================================
def plot_fig1():
    fig, ax = plt.subplots(figsize=(12, 7.2), facecolor='white')
    ax.set_facecolor('white')
    ax.axis('off')
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)

    # Títulos de las tres columnas arquitectónicas
    ax.text(0.13, 0.86, "CAPA DE PRESENTACIÓN", ha='center', va='center', fontsize=9.2, fontweight='bold', color='#1B4F72',
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#EBF5FB", edgecolor="#A9CCE3", lw=1.0))
    ax.text(0.505, 0.86, "CAPA DE LÓGICA Y PERSISTENCIA", ha='center', va='center', fontsize=9.2, fontweight='bold', color='#145A32',
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#EAFAF1", edgecolor="#A9DFBF", lw=1.0))
    ax.text(0.865, 0.86, "CAPA DE ORQUESTACIÓN E IAM", ha='center', va='center', fontsize=9.2, fontweight='bold', color='#7D6608',
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#FEF9E7", edgecolor="#F9E79F", lw=1.0))

    # Bloques de Componentes con dimensiones balanceadas
    boxes = [
        {"name": "React 18 / Vite UI\n(Portal Web Operativo)\nPuerto 3001", "xy": (0.04, 0.52), "w": 0.18, "h": 0.26, "c": "#EBF5FB", "b": "#2471A3"},
        {"name": "FastAPI REST Core\n(JWT, RBAC & Core JML)\nPuerto 8000", "xy": (0.39, 0.52), "w": 0.23, "h": 0.26, "c": "#EAFaf1", "b": "#229954"},
        {"name": "n8n Orchestrator\n(Workflows Asíncronos)\nPuerto 5678", "xy": (0.77, 0.52), "w": 0.19, "h": 0.26, "c": "#FEF9E7", "b": "#D4AC0D"},
        {"name": "PostgreSQL 15 Relational\n(ACID & Telemetría Forense)\nPuerto 5433", "xy": (0.39, 0.12), "w": 0.23, "h": 0.26, "c": "#EAECEE", "b": "#34495E"},
        {"name": "Mock IAM Adapters\n(Entra ID, AD, Google)\nZero Trust Engine", "xy": (0.77, 0.12), "w": 0.19, "h": 0.26, "c": "#F5EEF8", "b": "#884EA0"},
    ]

    for b in boxes:
        rect = patches.FancyBboxPatch(b["xy"], b["w"], b["h"], boxstyle="round,pad=0.015", 
                                      linewidth=1.8, edgecolor=b["b"], facecolor=b["c"])
        ax.add_patch(rect)
        ax.text(b["xy"][0] + b["w"]/2, b["xy"][1] + b["h"]/2, b["name"],
                ha='center', va='center', fontsize=9.0, fontweight='bold', color='#1A1A1A')

    # 1. UI -> FastAPI (Horizontal en y=0.65)
    ax.annotate('', xy=(0.385, 0.65), xytext=(0.225, 0.65),
                arrowprops=dict(arrowstyle="->", color="#2471A3", lw=2.2))
    ax.text(0.305, 0.68, "REST / HTTPS\nBearer JWT (HS256)", ha='center', va='bottom', fontsize=7.8,
            fontweight='bold', color='#1B4F72',
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#2471A3", lw=0.9))

    # 2. FastAPI -> n8n (Horizontal superior en y=0.70)
    ax.annotate('', xy=(0.765, 0.70), xytext=(0.625, 0.70),
                arrowprops=dict(arrowstyle="->", color="#B7950B", lw=2.0))
    ax.text(0.695, 0.73, "Webhook POST\nx-jml-api-key", ha='center', va='bottom', fontsize=7.8,
            fontweight='bold', color='#7D6608',
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#B7950B", lw=0.9))

    # 3. n8n -> FastAPI (Horizontal inferior en y=0.60)
    ax.annotate('', xy=(0.625, 0.60), xytext=(0.765, 0.60),
                arrowprops=dict(arrowstyle="->", color="#1E8449", lw=2.0))
    ax.text(0.695, 0.57, "Callback REST\nExecution status", ha='center', va='top', fontsize=7.8,
            fontweight='bold', color='#145A32',
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#1E8449", lw=0.9))

    # 4. FastAPI <-> PostgreSQL (Vertical en x=0.505)
    ax.annotate('', xy=(0.505, 0.385), xytext=(0.505, 0.515),
                arrowprops=dict(arrowstyle="<->", color="#34495E", lw=2.0))
    ax.text(0.485, 0.45, "SQLAlchemy 2.0\nACID Transactions", ha='right', va='center', fontsize=7.8,
            fontweight='bold', color='#212F3D',
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#34495E", lw=0.9))

    # 5. n8n -> Mock IAM (Vertical en x=0.865)
    ax.annotate('', xy=(0.865, 0.385), xytext=(0.865, 0.515),
                arrowprops=dict(arrowstyle="->", color="#884EA0", lw=2.0))
    ax.text(0.885, 0.45, "Identity Actions\n(Provision / Revoke)", ha='left', va='center', fontsize=7.8,
            fontweight='bold', color='#512E5F',
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#884EA0", lw=0.9))

    # 6. Mock IAM -> PostgreSQL (Horizontal inferior en y=0.25)
    ax.annotate('', xy=(0.625, 0.25), xytext=(0.765, 0.25),
                arrowprops=dict(arrowstyle="->", color="#34495E", lw=2.0))
    ax.text(0.695, 0.28, "_sync_from_db()\nZero Trust Probe", ha='center', va='bottom', fontsize=7.8,
            fontweight='bold', color='#212F3D',
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#34495E", lw=0.9))

    ax.set_title("Figura 1: Arquitectura de Microservicios Orquestados y Seguridad de Integraciones JML",
                 fontsize=12.5, fontweight='bold', pad=14, color='#1A1A1A')

    out = os.path.join(FIG_DIR, "fig1_arquitectura_orquestacion.png")
    plt.savefig(out, dpi=600, facecolor='white', bbox_inches='tight')
    plt.close()
    print(f"[OK 600 DPI] Generada: {out}")

# =============================================================
# FIGURA 2: Distribución de Latencias por Tipo de Evento (Boxplots)
# =============================================================
def plot_fig2():
    fig, ax = plt.subplots(figsize=(8.8, 5.8), facecolor='white')
    ax.set_facecolor('white')

    joiner_lats = [float(r["latency_seconds"]) for r in records if r["event_type"] == "JOINER"]
    mover_lats = [float(r["latency_seconds"]) for r in records if r["event_type"] == "MOVER"]
    leaver_lats = [float(r["latency_seconds"]) for r in records if r["event_type"] == "LEAVER"]
    all_lats = [float(r["latency_seconds"]) for r in records]

    data = [joiner_lats, mover_lats, leaver_lats, all_lats]
    medians = [np.median(d) for d in data]

    # Incorporar la mediana directamente en la etiqueta del eje X para evitar colisiones
    labels = [
        f"JOINER (N=40)\nMed: {medians[0]:.3f} s",
        f"MOVER (N=30)\nMed: {medians[1]:.3f} s",
        f"LEAVER (N=30)\nMed: {medians[2]:.3f} s",
        f"GLOBAL (N=100)\nMed: {medians[3]:.3f} s"
    ]
    colors = ["#2E86C1", "#E67E22", "#27AE60", "#34495E"]

    bp = ax.boxplot(data, tick_labels=labels, patch_artist=True,
                    medianprops=dict(color='#000000', linewidth=2.2),
                    boxprops=dict(linewidth=1.3),
                    whiskerprops=dict(color='#222222', linewidth=1.2),
                    capprops=dict(color='#222222', linewidth=1.2),
                    flierprops=dict(marker='o', markerfacecolor='#C0392B', markeredgecolor='#922B21', markersize=6, alpha=0.75))

    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.65)
        patch.set_edgecolor('#1A1A1A')

    # Anotación explicativa de Outlier en Mover
    ax.annotate("Outlier (1.720 s):\nCarga en frío de catálogos",
                xy=(2, 1.7203), xytext=(2.35, 1.55),
                arrowprops=dict(arrowstyle="->", color="#C0392B", lw=1.3),
                fontsize=8.5, fontweight='bold', color="#922B21",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#FDEDEC", edgecolor="#C0392B", lw=0.8))

    ax.set_ylim(0.12, 1.95)
    ax.set_ylabel("Latencia de Ejecución del Ciclo (segundos)", fontsize=10.5, fontweight='bold')
    ax.set_xlabel("Fase del Ciclo de Vida del Usuario (JML) y Mediana Observada", fontsize=10.5, fontweight='bold')
    ax.set_title("Figura 2: Distribución Empírica de Latencias de Orquestación por Tipo de Evento JML",
                 fontsize=11.5, fontweight='bold', pad=14)
    ax.grid(axis='y', linestyle='--', alpha=0.75)

    out = os.path.join(FIG_DIR, "fig2_distribucion_latencias_boxplots.png")
    plt.savefig(out, dpi=600, facecolor='white', bbox_inches='tight')
    plt.close()
    print(f"[OK 600 DPI] Generada: {out}")

# =============================================================
# FIGURA 3: Rendimiento Temporal Secuencial de los 100 Eventos
# =============================================================
def plot_fig3():
    fig, ax = plt.subplots(figsize=(10.8, 5.6), facecolor='white')
    ax.set_facecolor('white')

    # Bandas sombreadas para diferenciar las tres fases
    ax.axvspan(0.5, 40.5, color='#EBF5FB', alpha=0.45, label='_nolegend_')
    ax.axvspan(40.5, 70.5, color='#FEF9E7', alpha=0.45, label='_nolegend_')
    ax.axvspan(70.5, 100.5, color='#EAFAF1', alpha=0.45, label='_nolegend_')

    # Líneas divisorias verticales
    ax.axvline(40.5, color='#AAB7B8', linestyle='--', linewidth=1.2)
    ax.axvline(70.5, color='#AAB7B8', linestyle='--', linewidth=1.2)

    # Etiquetas de zona superior sin colisión
    ax.text(20.5, 1.84, "FASE JOINER (N=40)", ha='center', va='center', fontsize=8.8, fontweight='bold', color='#1B4F72',
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#EBF5FB", edgecolor="#A9CCE3", lw=0.8))
    ax.text(55.5, 1.84, "FASE MOVER (N=30)", ha='center', va='center', fontsize=8.8, fontweight='bold', color='#7D6608',
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#FEF9E7", edgecolor="#F9E79F", lw=0.8))
    ax.text(85.5, 1.84, "FASE LEAVER (N=30)", ha='center', va='center', fontsize=8.8, fontweight='bold', color='#145A32',
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#EAFAF1", edgecolor="#A9DFBF", lw=0.8))

    x_j, y_j = [], []
    x_m, y_m = [], []
    x_l, y_l = [], []

    for i, r in enumerate(records, 1):
        lat = float(r["latency_seconds"])
        t = r["event_type"]
        if t == "JOINER":
            x_j.append(i); y_j.append(lat)
        elif t == "MOVER":
            x_m.append(i); y_m.append(lat)
        elif t == "LEAVER":
            x_l.append(i); y_l.append(lat)

    ax.scatter(x_j, y_j, color="#2E86C1", label="JOINER (Alta inicial)", alpha=0.85, s=36, edgecolors='none')
    ax.scatter(x_m, y_m, color="#E67E22", label="MOVER (Cálculo diferencial)", alpha=0.85, s=36, edgecolors='none')
    ax.scatter(x_l, y_l, color="#27AE60", label="LEAVER (Baja defensiva)", alpha=0.85, s=36, edgecolors='none')

    # Media móvil ventana 5
    all_lats = [float(r["latency_seconds"]) for r in records]
    window = 5
    moving_avg = np.convolve(all_lats, np.ones(window)/window, mode='valid')
    ax.plot(range(window, len(all_lats) + 1), moving_avg, color="#900C3F", linewidth=2.0, linestyle='-', label=f"Media Móvil (k={window})")

    # Línea promedio global
    global_mean = metrics["latencias_segundos"]["global"]["mean"]
    ax.axhline(global_mean, color="#34495E", linestyle=':', linewidth=1.5, label=f"Media Global ({global_mean:.3f} s)")

    # Anotación explicativa pico evento 43
    ax.annotate("Evento 43 (1.720 s):\nInicialización de catálogos",
                xy=(43, 1.7203), xytext=(48, 1.48),
                arrowprops=dict(arrowstyle="->", color="#900C3F", lw=1.2),
                fontsize=8, fontweight='bold', color="#900C3F",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#900C3F", lw=0.8))

    ax.set_xlim(0, 101)
    ax.set_ylim(0.10, 1.98)
    ax.set_xlabel("Número de Evento Secuencial en la Cohorte (1 a 100)", fontsize=10.5, fontweight='bold')
    ax.set_ylabel("Latencia de Procesamiento (segundos)", fontsize=10.5, fontweight='bold')
    ax.set_title("Figura 3: Telemetría de Latencia en Tiempo Real para los 100 Eventos Experimentales",
                 fontsize=11.5, fontweight='bold', pad=14)

    # Ubicación de la leyenda en 'upper left' (zona despejada sin datos superiores)
    ax.legend(loc='upper left', bbox_to_anchor=(0.02, 0.90), frameon=True, facecolor='white', framealpha=0.92, fontsize=8.2)
    ax.grid(True, linestyle='--', alpha=0.75)

    out = os.path.join(FIG_DIR, "fig3_rendimiento_temporal_eventos.png")
    plt.savefig(out, dpi=600, facecolor='white', bbox_inches='tight')
    plt.close()
    print(f"[OK 600 DPI] Generada: {out}")

# =============================================================
# FIGURA 4: Dinámica Diferencial de Privilegios (PoLP)
# =============================================================
def plot_fig4():
    fig, ax = plt.subplots(figsize=(9.0, 5.5), facecolor='white')
    ax.set_facecolor('white')

    categories = ['JOINER\n(N=40)', 'MOVER\n(N=30)', 'LEAVER\n(N=30)']
    grants = [123, 7, 0]
    revokes = [0, 3, 0]
    accounts_disabled = [0, 0, 90]  # 30 colaboradores x 3 cuentas (Entra ID, AD, Google)

    x = np.arange(len(categories))
    width = 0.25

    rects1 = ax.bar(x - width, grants, width, label='Permisos Otorgados (Δgrant)', color='#2E86C1', alpha=0.85, edgecolor='#111111')
    rects2 = ax.bar(x, revokes, width, label='Permisos Revocados (Δrevoke)', color='#C0392B', alpha=0.85, edgecolor='#111111')
    rects3 = ax.bar(x + width, accounts_disabled, width, label='Cuentas Desactivadas (Revocación Total)', color='#884EA0', alpha=0.85, edgecolor='#111111')

    # Anotaciones numéricas sobre barras no nulas
    for rect in list(rects1) + list(rects2) + list(rects3):
        height = rect.get_height()
        if height > 0:
            ax.annotate(f'{height}',
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 4), textcoords="offset points",
                        ha='center', va='bottom', fontsize=9.5, fontweight='bold', color='#111111')

    # Texto explicativo para LEAVER colocado limpiamente con flecha indicativa
    ax.annotate("LEAVER: 90 Cuentas Suspendidas\n(100% Revocación - 0 Residuales)",
                xy=(2 + width - 0.02, 60), xytext=(1.40, 115),
                arrowprops=dict(arrowstyle="->", color="#884EA0", lw=1.3),
                fontsize=8.5, fontweight='bold', color='#512E5F',
                bbox=dict(boxstyle="round,pad=0.35", facecolor="#F5EEF8", edgecolor="#884EA0", lw=0.9))

    ax.set_ylim(0, 150)
    ax.set_ylabel("Cantidad Acumulada de Permisos / Cuentas", fontsize=10.5, fontweight='bold')
    ax.set_xlabel("Fase de Ciclo de Vida IAM", fontsize=10.5, fontweight='bold')
    ax.set_title("Figura 4: Dinámica Diferencial de Concesión y Revocación de Privilegios (PoLP)",
                 fontsize=11.5, fontweight='bold', pad=14)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=10, fontweight='bold')
    ax.legend(loc='upper right', frameon=True, facecolor='white', framealpha=0.92, fontsize=8.8)
    ax.grid(axis='y', linestyle='--', alpha=0.75)

    out = os.path.join(FIG_DIR, "fig4_matriz_confusion_permisos_mover.png")
    plt.savefig(out, dpi=600, facecolor='white', bbox_inches='tight')
    plt.close()
    print(f"[OK 600 DPI] Generada: {out}")

# =============================================================
# FIGURA 5: Comparativa de Tiempos Manual vs Automatizado (SLA)
# =============================================================
def plot_fig5():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 5.0), facecolor='white')
    ax1.set_facecolor('white')
    ax2.set_facecolor('white')

    fases = ['JOINER', 'MOVER', 'LEAVER']
    manual_hours = [8.0, 24.0, 4.0]
    auto_seconds = [
        metrics["latencias_segundos"]["joiner"]["mean"],
        metrics["latencias_segundos"]["mover"]["mean"],
        metrics["latencias_segundos"]["leaver"]["mean"]
    ]
    speedups = ["73,133×", "213,755×", "51,227×"]

    # Panel 1: Tiempo Manual IT (Horas)
    colors_man = ['#7F8C8D', '#95A5A6', '#BDC3C7']
    bars1 = ax1.bar(fases, manual_hours, color=colors_man, edgecolor='#333333', width=0.45)
    for b in bars1:
        y = b.get_height()
        ax1.text(b.get_x() + b.get_width()/2, y + 0.6, f"{y:.1f} h", ha='center', va='bottom', fontsize=9.5, fontweight='bold')
    ax1.set_ylabel("Tiempo Medio de Proceso Manual (Horas)", fontsize=10, fontweight='bold')
    ax1.set_ylim(0, 30)
    ax1.set_title("A. Proceso Manual Tradicional (Mesa IT)", fontsize=10.5, fontweight='bold')
    ax1.grid(axis='y', linestyle='--', alpha=0.75)

    # Panel 2: Plataforma Automatizada JML (Segundos)
    colors_auto = ['#2E86C1', '#E67E22', '#27AE60']
    bars2 = ax2.bar(fases, auto_seconds, color=colors_auto, edgecolor='#333333', width=0.45)
    for i, b in enumerate(bars2):
        y = b.get_height()
        ax2.text(b.get_x() + b.get_width()/2, y + 0.018, f"{y:.3f} s", ha='center', va='bottom', fontsize=9.5, fontweight='bold')
        # Badge de factor de aceleración
        ax2.text(b.get_x() + b.get_width()/2, y / 2, f"G: {speedups[i]}", ha='center', va='center',
                 fontsize=8.2, fontweight='bold', color='white',
                 bbox=dict(boxstyle="round,pad=0.2", facecolor="#111111", alpha=0.6, lw=0))

    ax2.set_ylabel("Tiempo Medio Automatizado (Segundos)", fontsize=10, fontweight='bold')
    ax2.set_ylim(0, 0.58)
    ax2.set_title("B. Plataforma JML Automatizada (Caso 14)", fontsize=10.5, fontweight='bold')
    ax2.grid(axis='y', linestyle='--', alpha=0.75)

    fig.suptitle("Figura 5: Comparativa de Tiempos de Aprovisionamiento: Operación Manual vs. Automatizada",
                 fontsize=12, fontweight='bold', y=0.98)

    out = os.path.join(FIG_DIR, "fig5_comparativa_ahorro_tiempo_manual_vs_auto.png")
    plt.savefig(out, dpi=600, facecolor='white', bbox_inches='tight')
    plt.close()
    print(f"[OK 600 DPI] Generada: {out}")

# =============================================================
# FIGURA 6: Cobertura de Cumplimiento Normativo y Telemetría
# =============================================================
def plot_fig6():
    fig, ax = plt.subplots(figsize=(10.8, 5.6), facecolor='white')
    ax.set_facecolor('white')

    controles = [
        "ISO 27001 A.5.15\n(Access Control RBAC)",
        "ISO 27001 A.5.16\n(Identity Lifecycle)",
        "ISO 27001 A.5.18\n(Access Rights PoLP)",
        "ISO 27001 A.8.15\n(Audit Logging / Telemetry)",
        "Post-Provisioning\nZero Trust Probe",
        "Idempotencia de Red\n(Zero Duplicate Side-Effects)"
    ]

    porcentajes = [100.0, 100.0, 100.0, 100.0, 100.0, 100.0]
    colores = ["#1B4F72", "#2874A6", "#1E8449", "#27AE60", "#D4AC0D", "#7D3C98"]

    y_pos = np.arange(len(controles))
    bars = ax.barh(y_pos, porcentajes, align='center', color=colores, alpha=0.85, edgecolor='#111111', height=0.55)

    for bar in bars:
        width = bar.get_width()
        ax.text(width - 5, bar.get_y() + bar.get_height()/2, f"{width:.1f}% Conforme",
                va='center', ha='right', fontsize=9.5, fontweight='bold', color='white')

    ax.set_yticks(y_pos)
    ax.set_yticklabels(controles, fontsize=9.5, fontweight='bold')
    ax.invert_yaxis()
    ax.set_xlim(0, 112)
    ax.set_xlabel("Tasa de Cumplimiento y Verificación Efectiva (%)", fontsize=10.5, fontweight='bold')
    ax.set_title("Figura 6: Cobertura de Verificación de Controles ISO/IEC 27001:2022 y Resiliencia IAM",
                 fontsize=11.5, fontweight='bold', pad=14)
    ax.grid(axis='x', linestyle='--', alpha=0.75)

    out = os.path.join(FIG_DIR, "fig6_trazabilidad_auditoria_cobertura.png")
    plt.savefig(out, dpi=600, facecolor='white', bbox_inches='tight')
    plt.close()
    print(f"[OK 600 DPI] Generada: {out}")

def main():
    print("Iniciando generación de figuras científicas a 600 DPI (Revisadas sin colisiones)...")
    plot_fig1()
    plot_fig2()
    plot_fig3()
    plot_fig4()
    plot_fig5()
    plot_fig6()
    print("\n[ÉXITO] Las 6 figuras científicas han sido exportadas a 600 DPI sin colisiones ni truncamiento.")

if __name__ == "__main__":
    main()
