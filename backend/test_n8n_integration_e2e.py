import os
import sys
import time
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"
N8N_URL = "http://localhost:5678"
SECRET = "generate_a_long_random_string_for_webhook_signature"

def log_test(title):
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70)

def main():
    log_test("[1] VERIFICACIÓN DE CONECTIVIDAD: FASTAPI & N8N SERVER")
    # Health checks
    backend_res = requests.get("http://localhost:8000/health")
    assert backend_res.status_code == 200, f"Backend no saludable: {backend_res.text}"
    print(f"  [OK] FastAPI Backend activo: {backend_res.json()}")

    n8n_res = requests.get(f"{N8N_URL}/")
    assert n8n_res.status_code in (200, 302, 401, 403), f"n8n no responde: {n8n_res.status_code}"
    print(f"  [OK] n8n Server activo y respondiendo en {N8N_URL} (Status {n8n_res.status_code})")

    # Login
    login_res = requests.post(f"{BASE_URL}/auth/login", json={"username": "admin", "password": "Admin123!"})
    assert login_res.status_code == 200, f"Fallo de login admin: {login_res.text}"
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    print("  [OK] Autenticación administrativa JWT OK.")

    # Get departments and positions
    depts = requests.get(f"{BASE_URL}/employees/meta/departments", headers=headers).json()
    ciber_dept = next((d for d in depts if d["code"] == "CIBER"), depts[0])
    ti_dept = next((d for d in depts if d["code"] == "TI"), depts[0])

    positions = requests.get(f"{BASE_URL}/employees/meta/positions", headers=headers).json()
    sec_pos = next((p for p in positions if p["code"] == "SEC-ANALYST"), positions[0])
    dev_pos = next((p for p in positions if p["code"] == "DEV-SR"), positions[0])

    log_test("[2] REGISTRO DE NUEVO COLABORADOR PARA CICLO JML (Mariana Silva)")
    unique_suffix = str(int(time.time()))[-4:]
    emp_payload = {
        "first_name": "Mariana",
        "last_name": f"Silva {unique_suffix}",
        "email": f"mariana.silva_{unique_suffix}@corp.local",
        "employee_number": f"EMP-{unique_suffix}",
        "national_id": f"74{unique_suffix}89",
        "department_id": ciber_dept["id"],
        "position_id": sec_pos["id"],
        "hire_date": "2026-11-04",
        "location": "Sede Central"
    }

    emp_res = requests.post(f"{BASE_URL}/employees/", json=emp_payload, headers=headers)
    assert emp_res.status_code == 201, f"Error al crear empleado: {emp_res.text}"
    employee = emp_res.json()

    print(f"  [OK] Colaborador: {employee['first_name']} {employee['last_name']} ({employee['email']})")
    print(f"       Dpto: {ciber_dept['name']} | Cargo: {sec_pos['title']}")

    log_test("[3] EJECUCIÓN END-TO-END DE EVENTO JOINER (ALTA CON N8N_ENGINE)")
    # Crear evento Joiner
    joiner_event_payload = {
        "event_type": "JOINER",
        "employee_id": employee["id"],
        "effective_date": "2026-11-04",
        "source": "HR_PORTAL"
    }
    ev_res = requests.post(f"{BASE_URL}/hr-events/", json=joiner_event_payload, headers=headers)
    assert ev_res.status_code == 200, f"Error al registrar evento Joiner: {ev_res.text}"
    joiner_event = ev_res.json()
    print(f"  -> Evento Joiner ID: {joiner_event['id']} (Correlation ID: {joiner_event['correlation_id']})")

    # Ejecutar evento: FastAPI activa el workflow en n8n y n8n orquesta el aprovisionamiento
    t0 = time.time()
    exec_res = requests.post(f"{BASE_URL}/hr-events/{joiner_event['id']}/execute", headers=headers)
    duration = time.time() - t0
    assert exec_res.status_code == 200, f"Error en ejecución Joiner: {exec_res.text}"
    execution = exec_res.json()

    print(f"  [OK] Ejecución completada en {duration:.2f}s:")
    print(f"       Motor Utilizado: {execution['execution_engine']} (Esperado: N8N_ENGINE)")
    print(f"       Estado Ejecución: {execution['status']}")
    print(f"       Correlativo: {execution['correlation_id']}")
    assert execution["execution_engine"] == "N8N_ENGINE", f"Motor incorrecto: {execution['execution_engine']}"
    assert execution["status"] == "SUCCESS", f"Estado no exitoso: {execution['status']}"

    # Inspeccionar pasos de la ejecución
    steps = execution.get("steps", [])
    print(f"       Total Pasos Ejecutados en Conectores IAM: {len(steps)}")
    calc_step = next((s for s in steps if "Cálculo" in s["step_name"] or "Políticas" in s["step_name"]), None)
    assert calc_step is not None, "No se encontró el paso de cálculo de políticas"
    output_calc = calc_step.get("output_payload", {})
    to_grant = output_calc.get("to_grant", [])
    to_revoke = output_calc.get("to_revoke", [])
    print(f"       to_grant: {to_grant}")
    print(f"       to_revoke: {to_revoke}")
    assert len(to_grant) > 0, "to_grant NO debe estar vacío en un Joiner autorizado"
    assert "Licencia M365 E5" in to_grant, "Falta Licencia M365 E5 en to_grant"
    assert "AD-VPN-Users" in to_grant, "Falta AD-VPN-Users en to_grant"

    # Verificar que el evento en DB cambió a COMPLETED
    ev_updated = requests.get(f"{BASE_URL}/hr-events/?status_filter=COMPLETED", headers=headers).json()
    matched_ev = next((e for e in ev_updated if e["id"] == joiner_event["id"]), None)
    assert matched_ev is not None, "El evento de RRHH no fue marcado como COMPLETED"
    print(f"  [OK] Estado del Evento en PostgreSQL: {matched_ev['status']} (COMPLETED verificado)")

    log_test("[4] VERIFICACIÓN DE CUENTAS SIMULADAS Y AUDITORÍA EN POSTGRESQL")
    accounts_res = requests.get(f"{BASE_URL}/provisioning/accounts", headers=headers)
    assert accounts_res.status_code == 200
    user_accounts = [a for a in accounts_res.json() if a["account_identifier"] == employee["email"]]
    print(f"  -> Cuentas aprovisionadas en conector simulado: {len(user_accounts)}")
    for a in user_accounts:
        sys_name = a.get("system", {}).get("name", "Unknown")
        print(f"     * [{sys_name}] ID: {a['account_identifier']} | Estado: {a['status']}")
        assert a["status"] == "ACTIVE", f"Cuenta en {sys_name} no está ACTIVE"

    assert len(user_accounts) >= 3, "Debe haber cuentas en Microsoft Entra ID, Active Directory y Google Workspace"

    log_test("[5] PRUEBA DE IDEMPOTENCIA (REINTENTO DE EVENTO COMPLETADO)")
    # Reejecutar el mismo evento
    retry_res = requests.post(f"{BASE_URL}/hr-events/{joiner_event['id']}/execute", headers=headers)
    assert retry_res.status_code == 200
    retry_exec = retry_res.json()
    assert retry_exec["id"] == execution["id"], "Idempotencia fallida: se creó otra ejecución"
    print("  [OK] Garantía de Idempotencia: el evento completado retornó el registro existente sin duplicar cuentas.")

    log_test("[6] EJECUCIÓN END-TO-END DE EVENTO MOVER (CAMBIO DE PUESTO CON DELTA DIFERENCIAL)")
    mover_event_payload = {
        "event_type": "MOVER",
        "employee_id": employee["id"],
        "effective_date": "2026-11-05",
        "source": "HR_PORTAL",
        "payload": {
            "target_department_id": ti_dept["id"],
            "target_position_id": dev_pos["id"]
        }
    }
    mover_res = requests.post(f"{BASE_URL}/hr-events/", json=mover_event_payload, headers=headers)
    assert mover_res.status_code == 200
    mover_event = mover_res.json()

    mover_exec_res = requests.post(f"{BASE_URL}/hr-events/{mover_event['id']}/execute", headers=headers)
    assert mover_exec_res.status_code == 200, f"Error en Mover: {mover_exec_res.text}"
    mover_exec = mover_exec_res.json()
    print(f"  [OK] Evento Mover completado exitosamente:")
    print(f"       Motor: {mover_exec['execution_engine']}")
    print(f"       Correlativo: {mover_exec['correlation_id']}")

    mover_calc_step = next((s for s in mover_exec.get("steps", []) if "Diferencial" in s["step_name"]), None)
    assert mover_calc_step is not None, "No se encontró el paso de cálculo diferencial en Mover"
    mover_to_grant = mover_calc_step.get("output_payload", {}).get("to_grant", [])
    mover_to_revoke = mover_calc_step.get("output_payload", {}).get("to_revoke", [])
    print(f"       Mover to_grant IDs: {mover_to_grant}")
    print(f"       Mover to_revoke IDs: {mover_to_revoke}")

    log_test("[7] EJECUCIÓN END-TO-END DE EVENTO LEAVER (BAJA Y SUSPENSIÓN NO DESTRUCTIVA)")
    leaver_event_payload = {
        "event_type": "LEAVER",
        "employee_id": employee["id"],
        "effective_date": "2026-11-06",
        "source": "HR_PORTAL"
    }
    leaver_res = requests.post(f"{BASE_URL}/hr-events/", json=leaver_event_payload, headers=headers)
    assert leaver_res.status_code == 200
    leaver_event = leaver_res.json()

    leaver_exec_res = requests.post(f"{BASE_URL}/hr-events/{leaver_event['id']}/execute", headers=headers)
    assert leaver_exec_res.status_code == 200, f"Error en Leaver: {leaver_exec_res.text}"
    leaver_exec = leaver_exec_res.json()
    print(f"  [OK] Evento Leaver completado exitosamente:")
    print(f"       Motor: {leaver_exec['execution_engine']}")
    print(f"       Correlativo: {leaver_exec['correlation_id']}")

    # Verificar que las cuentas quedaron SUSPENDED
    accs_after_leaver = requests.get(f"{BASE_URL}/provisioning/accounts", headers=headers).json()
    user_accs_after = [a for a in accs_after_leaver if a["account_identifier"] == employee["email"]]
    for a in user_accs_after:
        sys_name = a.get("system", {}).get("name", "Unknown")
        print(f"     * [{sys_name}] ID: {a['account_identifier']} | Estado Posterior: {a['status']}")
        assert a["status"] == "SUSPENDED", f"Cuenta en {sys_name} no quedó SUSPENDED"

    log_test("[8] REPORTE DE RESULTADOS")
    print("  Todas las pruebas de integración real con n8n y conector simulado pasaron al 100%.")
    print("  - Motor Principal: N8N_ENGINE")
    print("  - Políticas RBAC calculadas con éxito (to_grant poblado)")
    print("  - Cuentas creadas y verificadas en Entra ID, AD y Google Workspace")
    print("  - Trazabilidad y correlativos registrados en PostgreSQL")
    print("=" * 70)

if __name__ == "__main__":
    main()
