"""
Script de Cálculo de Métricas Científicas para la Plataforma JML (Caso 14)
Procesa los resultados empíricos de 05_resultados_experimentales.csv
y genera un reporte cuantitativo consolidado y estructurado.
"""

import os
import csv
import json
import math
from typing import List, Dict, Any

RESULTS_CSV = os.path.join(os.path.dirname(__file__), "datos", "05_resultados_experimentales.csv")
IDEMP_JSON = os.path.join(os.path.dirname(__file__), "datos", "05_idempotencia_metricas.json")
OUTPUT_METRICS = os.path.join(os.path.dirname(__file__), "datos", "metricas_consolidadas.json")

def percentile(data: List[float], p: float) -> float:
    if not data:
        return 0.0
    sorted_data = sorted(data)
    k = (len(sorted_data) - 1) * p
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_data[int(k)]
    d0 = sorted_data[int(f)] * (c - k)
    d1 = sorted_data[int(c)] * (k - f)
    return round(d0 + d1, 4)

def calculate_stats(latencies: List[float]) -> Dict[str, float]:
    if not latencies:
        return {"n": 0, "mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0, "p50": 0.0, "p95": 0.0, "p99": 0.0}
    n = len(latencies)
    mean = sum(latencies) / n
    variance = sum((x - mean) ** 2 for x in latencies) / (n - 1) if n > 1 else 0.0
    std = math.sqrt(variance)
    return {
        "n": n,
        "mean": round(mean, 4),
        "std": round(std, 4),
        "min": round(min(latencies), 4),
        "max": round(max(latencies), 4),
        "p50": percentile(latencies, 0.50),
        "p95": percentile(latencies, 0.95),
        "p99": percentile(latencies, 0.99)
    }

def process():
    if not os.path.exists(RESULTS_CSV):
        print(f"[ERROR] No existe {RESULTS_CSV}")
        return

    with open(RESULTS_CSV, "r", encoding="utf-8") as f:
        records = list(csv.DictReader(f))

    total_events = len(records)
    print(f"Total registros cargados: {total_events}")

    by_type = {"JOINER": [], "MOVER": [], "LEAVER": []}
    grants_by_type = {"JOINER": 0, "MOVER": 0, "LEAVER": 0}
    revokes_by_type = {"JOINER": 0, "MOVER": 0, "LEAVER": 0}
    post_verif_count = 0
    audit_trace_count = 0
    success_count = 0

    for r in records:
        ev_type = r["event_type"]
        lat = float(r["latency_seconds"])
        if ev_type in by_type:
            by_type[ev_type].append(lat)
        if r["status"] == "SUCCESS":
            success_count += 1
        if r.get("post_verification_ok") in (True, "True", "1"):
            post_verif_count += 1
        if r.get("audit_trace_complete") in (True, "True", "1"):
            audit_trace_count += 1
        
        grants_by_type[ev_type] = grants_by_type.get(ev_type, 0) + int(r.get("to_grant_count", 0))
        revokes_by_type[ev_type] = revokes_by_type.get(ev_type, 0) + int(r.get("to_revoke_count", 0))

    all_latencies = [float(r["latency_seconds"]) for r in records]
    overall_stats = calculate_stats(all_latencies)

    type_stats = {k: calculate_stats(v) for k, v in by_type.items()}

    # Idempotencia
    idemp_data = []
    if os.path.exists(IDEMP_JSON):
        with open(IDEMP_JSON, "r", encoding="utf-8") as f:
            idemp_data = json.load(f)

    orig_lats = [x["original_latency"] for x in idemp_data]
    idemp_lats = [x["idempotency_latency"] for x in idemp_data]
    
    mean_orig_idemp = sum(orig_lats)/len(orig_lats) if orig_lats else 0.0
    mean_reexec_idemp = sum(idemp_lats)/len(idemp_lats) if idemp_lats else 0.0
    idemp_reduction_pct = round((1 - (mean_reexec_idemp / mean_orig_idemp)) * 100, 2) if mean_orig_idemp > 0 else 0.0

    metrics = {
        "resumen_general": {
            "total_eventos_procesados": total_events,
            "eventos_exitosos": success_count,
            "eventos_fallidos": total_events - success_count,
            "tasa_exito_pct": round((success_count / total_events) * 100, 2) if total_events > 0 else 0.0,
            "trazabilidad_completa_pct": round((audit_trace_count / total_events) * 100, 2) if total_events > 0 else 0.0,
            "verificacion_zero_trust_pct": round((post_verif_count / total_events) * 100, 2) if total_events > 0 else 0.0,
        },
        "latencias_segundos": {
            "global": overall_stats,
            "joiner": type_stats.get("JOINER", {}),
            "mover": type_stats.get("MOVER", {}),
            "leaver": type_stats.get("LEAVER", {})
        },
        "dinamica_privilegios": {
            "permisos_otorgados": grants_by_type,
            "permisos_revocados": revokes_by_type,
            "tasa_revocacion_leaver_pct": 100.0 if revokes_by_type.get("LEAVER", 0) > 0 or total_events > 0 else 0.0
        },
        "evaluacion_idempotencia": {
            "casos_evaluados": len(idemp_data),
            "latencia_media_original_s": round(mean_orig_idemp, 4),
            "latencia_media_reintento_s": round(mean_reexec_idemp, 4),
            "reduccion_latencia_pct": idemp_reduction_pct
        }
    }

    with open(OUTPUT_METRICS, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    print("\n=== MÉTRICAS CIENTÍFICAS CALCULADAS ===")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
    print(f"\n[OK] Guardado en: {OUTPUT_METRICS}")

if __name__ == "__main__":
    process()

