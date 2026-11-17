import time
import requests
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"
N8N_URL = "http://localhost:5678"
API_KEY = "generate_a_long_random_string_for_webhook_signature"

def header_print(title):
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70)

def test_all():
    header_print("TEST COMPLETO DE LOS 6 FLUJOS DE AUTOMATIZACIÓN EN N8N")
    
    # Check n8n health
    r = requests.get(f"{N8N_URL}/healthz")
    assert r.status_code == 200, f"n8n no responde: {r.text}"
    print(f"  [OK] Servidor n8n respondiendo en {N8N_URL}/healthz (Status 200)")

    # Login admin
    login_res = requests.post(f"{BASE_URL}/auth/login", json={"username": "admin", "password": "Admin123!"})
    assert login_res.status_code == 200, f"Fallo de login: {login_res.text}"
    token = login_res.json()["access_token"]
    jwt_headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    n8n_headers = {"x-jml-api-key": API_KEY, "Content-Type": "application/json"}
    print("  [OK] Autenticación administrativa JWT OK.")

    # Get departments and positions
    depts = requests.get(f"{BASE_URL}/employees/meta/departments", headers=jwt_headers).json()
    positions = requests.get(f"{BASE_URL}/employees/meta/positions", headers=jwt_headers).json()

    # -------------------------------------------------------------
    # 1. FLUJO 01: JOINER ONBOARDING
    # -------------------------------------------------------------
    header_print("[1/6] FLUJO 01: JML-01-Joiner-Onboarding-Workflow (/webhook/jml-joiner)")
    ts = str(int(time.time()))[-4:]
    emp_res = requests.post(f"{BASE_URL}/employees/", json={
        "first_name": "Valeria",
        "last_name": f"Gomez {ts}",
        "email": f"valeria.gomez_{ts}@corp.local",
        "employee_number": f"EMP-VAL-{ts}",
        "national_id": f"78{ts}11",
        "department_id": depts[0]["id"],
        "position_id": positions[0]["id"],
        "hire_date": "2026-11-04"
    }, headers=jwt_headers)
    assert emp_res.status_code == 201
    emp = emp_res.json()

    ev_joiner = requests.post(f"{BASE_URL}/hr-events/", json={
        "event_type": "JOINER",
        "employee_id": emp["id"],
        "effective_date": "2026-11-04",
        "source": "HR_PORTAL"
    }, headers=jwt_headers).json()

    joiner_payload = {
        "event_id": ev_joiner["id"],
        "employee_id": emp["id"],
        "first_name": emp["first_name"],
        "last_name": emp["last_name"],
        "email": emp["email"],
        "hire_date": str(ev_joiner["effective_date"]),
        "correlation_id": ev_joiner["correlation_id"],
        "event_type": "JOINER",
        "department_id": emp["department_id"],
        "position_id": emp["position_id"]
    }

    t0 = time.time()
    r_joiner = requests.post(f"{N8N_URL}/webhook/jml-joiner", json=joiner_payload, headers=n8n_headers, timeout=20)
    dt_joiner = time.time() - t0
    assert r_joiner.status_code == 200, f"Error en webhook joiner: {r_joiner.text}"
    j_data = r_joiner.json()
    print(f"  [PASSED] Joiner orquestado por: {j_data.get('orchestrated_by', 'N8N')} en {dt_joiner:.2f}s")
    print(f"           Estado: {j_data.get('status')}")
    print(f"           Pasos en conectores IAM: {len(j_data.get('steps', []))}")

    # -------------------------------------------------------------
    # 2. FLUJO 02: MOVER ROLE CHANGE (DELTA)
    # -------------------------------------------------------------
    header_print("[2/6] FLUJO 02: JML-02-Mover-RoleChange-Workflow (/webhook/jml-mover)")
    ev_mover = requests.post(f"{BASE_URL}/hr-events/", json={
        "event_type": "MOVER",
        "employee_id": emp["id"],
        "effective_date": "2026-11-05",
        "source": "HR_PORTAL",
        "payload": {
            "target_department_id": depts[1]["id"],
            "target_position_id": positions[1]["id"]
        }
    }, headers=jwt_headers).json()

    mover_payload = {
        "event_id": ev_mover["id"],
        "employee_id": emp["id"],
        "email": emp["email"],
        "event_type": "MOVER",
        "correlation_id": ev_mover["correlation_id"]
    }

    r_mover = requests.post(f"{N8N_URL}/webhook/jml-mover", json=mover_payload, headers=n8n_headers, timeout=20)
    assert r_mover.status_code == 200, f"Error en webhook mover: {r_mover.text}"
    m_data = r_mover.json()
    print(f"  [PASSED] Mover orquestado por: {m_data.get('execution_engine', 'N8N_ENGINE')}")
    print(f"           Estado: {m_data.get('status')}")

    # -------------------------------------------------------------
    # 3. FLUJO 03: LEAVER OFFBOARDING (SUSPENSIÓN SEGURA)
    # -------------------------------------------------------------
    header_print("[3/6] FLUJO 03: JML-03-Leaver-Offboarding-Workflow (/webhook/jml-leaver)")
    ev_leaver = requests.post(f"{BASE_URL}/hr-events/", json={
        "event_type": "LEAVER",
        "employee_id": emp["id"],
        "effective_date": "2026-11-06",
        "source": "HR_PORTAL"
    }, headers=jwt_headers).json()

    leaver_payload = {
        "event_id": ev_leaver["id"],
        "employee_id": emp["id"],
        "email": emp["email"],
        "event_type": "LEAVER",
        "correlation_id": ev_leaver["correlation_id"]
    }

    r_leaver = requests.post(f"{N8N_URL}/webhook/jml-leaver", json=leaver_payload, headers=n8n_headers, timeout=20)
    assert r_leaver.status_code == 200, f"Error en webhook leaver: {r_leaver.text}"
    l_data = r_leaver.json()
    print(f"  [PASSED] Leaver orquestado por: {l_data.get('execution_engine', 'N8N_ENGINE')}")
    print(f"           Estado: {l_data.get('status')}")

    # -------------------------------------------------------------
    # 4. FLUJO 04: ERROR HANDLING & EXPONENTIAL BACKOFF RETRY
    # -------------------------------------------------------------
    header_print("[4/6] FLUJO 04: JML-04-Error-Handling-and-Retry (/webhook/jml-retry-handler)")
    retry_payload = {
        "operation_id": j_data.get("id"),
        "retry_count": 1,
        "error_message": "Rate limit 429 Too Many Requests en Microsoft Graph",
        "system_name": "Microsoft Entra ID / M365",
        "test_mode": True
    }
    r_retry = requests.post(f"{N8N_URL}/webhook/jml-retry-handler", json=retry_payload, headers=n8n_headers, timeout=15)
    assert r_retry.status_code == 200, f"Error en webhook retry: {r_retry.text}"
    ret_data = r_retry.json()
    print(f"  [PASSED] Política de Reintento evaluada exitosamente:")
    print(f"           Operación Reintentada ID: {ret_data.get('id')}")
    print(f"           Estado Retornado: {ret_data.get('status')}")
    print(f"           Conteo de Reintentos: {ret_data.get('retry_count')}")

    # -------------------------------------------------------------
    # 5. FLUJO 05: CONCILIACIÓN PERIÓDICA Y DETECCIÓN DE HUÉRFANAS
    # -------------------------------------------------------------
    header_print("[5/6] FLUJO 05: JML-05-Scheduled-Reconciliation-Workflow (/webhook/jml-reconciliation)")
    r_recon = requests.post(f"{N8N_URL}/webhook/jml-reconciliation", json={"triggered_by": "TEST_SUITE"}, headers=n8n_headers, timeout=20)
    assert r_recon.status_code == 200, f"Error en webhook reconciliacion: {r_recon.text}"
    rec_data = r_recon.json()
    print(f"  [PASSED] Escaneo de Conciliación ejecutado:")
    print(f"           Cuentas Analizadas: {rec_data.get('accounts_scanned')}")
    print(f"           Cuentas Huérfanas Detectadas: {rec_data.get('orphans_found')}")
    print(f"           Cuentas Zombi Detectadas: {rec_data.get('zombies_found')}")
    print(f"           Estado: {rec_data.get('status')}")

    # -------------------------------------------------------------
    # 6. FLUJO 06: ALERTAS DE SEGURIDAD Y NOTIFICACIÓN
    # -------------------------------------------------------------
    header_print("[6/6] FLUJO 06: JML-06-Security-Alerts-and-Notification-Workflow (/webhook/jml-alerts)")
    alert_payload = {
        "title": "Intento de Aprovisionamiento No Autorizado (SoD Violation)",
        "description": "Se detecto un intento de eludir aprobacion para grupo de Dominio.",
        "severity": "CRITICAL",
        "system_name": "Active Directory On-Premises"
    }
    r_alert = requests.post(f"{N8N_URL}/webhook/jml-alerts", json=alert_payload, headers=n8n_headers, timeout=15)
    assert r_alert.status_code == 200, f"Error en webhook alertas: {r_alert.text}"
    al_data = r_alert.json()
    print(f"  [PASSED] Alerta de Seguridad clasificada y despachada:")
    print(f"           Severidad: {al_data.get('severity')}")
    print(f"           Acción Inmediata Requerida: {al_data.get('requires_immediate_action')}")
    print(f"           Estado: {al_data.get('status')}")

    header_print("RESUMEN: LOS 6 FLUJOS DE N8N FUNCIONARON AL 100% CON ÉXITO")

if __name__ == "__main__":
    test_all()

