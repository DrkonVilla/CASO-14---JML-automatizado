from datetime import date
from app.models.hr import Employee, HREvent, Department, Position
from app.models.provisioning import Account, AccountEntitlement

def test_joiner_mover_leaver_lifecycle(client, admin_headers, db_session):
    # --- 1. JOINER PHASE ---
    dept = db_session.query(Department).filter(Department.code == "TI").first()
    pos = db_session.query(Position).filter(Position.code == "DEV-SR").first()

    new_emp = Employee(
        employee_number="EMP-TEST-999",
        first_name="Guillermo",
        last_name="Prado",
        email="guillermo.prado@corp.local",
        national_id="DNI-9990001",
        department_id=dept.id,
        position_id=pos.id,
        status="PENDING_JOIN",
        hire_date=date.today()
    )
    db_session.add(new_emp)
    db_session.commit()
    db_session.refresh(new_emp)

    # Register JOINER event
    joiner_resp = client.post("/api/v1/hr-events/", headers=admin_headers, json={
        "event_type": "JOINER",
        "employee_id": new_emp.id,
        "effective_date": str(date.today()),
        "source": "HR_PORTAL"
    })
    assert joiner_resp.status_code == 200
    event_data = joiner_resp.json()
    event_id = event_data["id"]

    # Execute JOINER
    exec_resp = client.post(f"/api/v1/hr-events/{event_id}/execute", headers=admin_headers)
    assert exec_resp.status_code == 200
    exec_data = exec_resp.json()
    assert exec_data["status"] == "SUCCESS"
    assert len(exec_data["steps"]) >= 3

    # Verify Employee is ACTIVE and has Accounts created
    db_session.refresh(new_emp)
    assert new_emp.status == "ACTIVE"

    accounts = db_session.query(Account).filter(Account.employee_id == new_emp.id).all()
    assert len(accounts) >= 3  # Entra ID, AD, Google Workspace
    for acc in accounts:
        assert acc.status == "ACTIVE"

    # Verify Idempotency: re-running does not fail or duplicate
    dup_exec = client.post(f"/api/v1/hr-events/{event_id}/execute", headers=admin_headers)
    assert dup_exec.status_code == 200
    assert dup_exec.json()["id"] == exec_data["id"]

    # --- 2. MOVER PHASE ---
    fin_dept = db_session.query(Department).filter(Department.code == "FIN").first()
    fin_pos = db_session.query(Position).filter(Position.code == "FIN-ACCOUNTANT").first()

    mover_resp = client.post("/api/v1/hr-events/", headers=admin_headers, json={
        "event_type": "MOVER",
        "employee_id": new_emp.id,
        "effective_date": str(date.today()),
        "payload": {
            "target_department_id": fin_dept.id,
            "target_position_id": fin_pos.id
        }
    })
    assert mover_resp.status_code == 200
    mover_event_id = mover_resp.json()["id"]

    mover_exec = client.post(f"/api/v1/hr-events/{mover_event_id}/execute", headers=admin_headers)
    assert mover_exec.status_code == 200
    assert mover_exec.json()["status"] == "SUCCESS"

    db_session.refresh(new_emp)
    assert new_emp.department_id == fin_dept.id
    assert new_emp.position_id == fin_pos.id

    # --- 3. LEAVER PHASE ---
    leaver_resp = client.post("/api/v1/hr-events/", headers=admin_headers, json={
        "event_type": "LEAVER",
        "employee_id": new_emp.id,
        "effective_date": str(date.today())
    })
    assert leaver_resp.status_code == 200
    leaver_event_id = leaver_resp.json()["id"]

    leaver_exec = client.post(f"/api/v1/hr-events/{leaver_event_id}/execute", headers=admin_headers)
    assert leaver_exec.status_code == 200
    assert leaver_exec.json()["status"] == "SUCCESS"

    db_session.refresh(new_emp)
    assert new_emp.status == "TERMINATED"

    # Verify all accounts are SUSPENDED (not deleted, preserving legal retention)
    leaver_accounts = db_session.query(Account).filter(Account.employee_id == new_emp.id).all()
    for acc in leaver_accounts:
        assert acc.status == "SUSPENDED"

