import os
import sys
import time
import traceback
from datetime import date, datetime

backend_dir = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, backend_dir)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi import Request

import app.models
from app.database import Base
from app.utils.seed_data import seed_database
from app.utils.security import create_access_token

# Test database
TEST_DB_FILE = os.path.join(backend_dir, "test_suite_fast.db")
if os.path.exists(TEST_DB_FILE):
    try:
        os.remove(TEST_DB_FILE)
    except Exception:
        pass

engine = create_engine(f"sqlite:///{TEST_DB_FILE}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def dummy_request(client_ip="127.0.0.1", session_id="sess-test-01"):
    return Request({
        "type": "http",
        "client": (client_ip, 50000),
        "headers": [(b"x-session-id", session_id.encode())]
    })

def run_suite():
    print("=" * 70, flush=True)
    print(" JML SECURITY PLATFORM - SUITE DE PRUEBAS AUTOMATIZADAS", flush=True)
    print("=" * 70, flush=True)

    print("[1/3] Inicializando base de datos de pruebas SQLite y datos sintéticos...", flush=True)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_database(db)
    db.commit()
    print("  -> Esquema relacional y parametrización RBAC inicializadas OK.\n", flush=True)

    from app.models.auth import User
    from app.models.hr import Employee, HREvent, Department, Position
    from app.models.provisioning import Account
    from app.models.governance import ApprovalRequest
    from app.schemas.auth import LoginRequest, UserCreate
    from app.schemas.hr import HREventCreate
    from app.schemas.governance import ApprovalCreate, ApprovalDecision, ModuleAccessLogCreate
    from app.schemas.reports import ReportGenerationRequest

    from app.api.v1.auth import login, get_current_user_profile
    from app.api.v1.users import list_users, create_user
    from app.api.v1.hr_events import create_hr_event, execute_hr_event
    from app.api.v1.approvals import create_approval_request, decide_approval
    from app.api.v1.provisioning import trigger_reconciliation
    from app.api.v1.audit import record_navigation_access, get_audit_logs
    from app.api.v1.reports import generate_report
    from app.api.v1.ai import detect_anomalies, query_assistant
    from app.schemas.ai import AIAnomalyDetectionRequest, AIAssistantQueryRequest

    admin_user = db.query(User).filter(User.username == "admin").first()
    hr_user = db.query(User).filter(User.username == "rrhh_user").first()
    it_user = db.query(User).filter(User.username == "operador_ti").first()
    auditor_user = db.query(User).filter(User.username == "auditor_user").first()

    req = dummy_request()
    passed = 0
    failed = 0

    def assert_test(name, fn):
        nonlocal passed, failed
        t0 = time.time()
        try:
            fn()
            dt = time.time() - t0
            print(f"  [OK] {name} ({dt:.3f}s)", flush=True)
            passed += 1
        except Exception as e:
            dt = time.time() - t0
            print(f"  [FAIL] {name} ({dt:.3f}s) -> Error: {str(e)}", flush=True)
            traceback.print_exc()
            failed += 1

    print("[2/3] Ejecutando pruebas unitarias y de integración end-to-end:", flush=True)

    # 1. Auth login success
    def t1():
        lreq = LoginRequest(username="admin", password="Admin123!")
        res = login(lreq, req, db)
        assert res["access_token"] is not None
        assert res["username"] == "admin"
        assert "Superadministrador" in res["roles"]
    assert_test("Módulo 1: Autenticación exitosa con JWT y emisión de sesión", t1)

    # 2. Auth invalid password
    def t2():
        lreq = LoginRequest(username="admin", password="WrongPassword!")
        try:
            login(lreq, req, db)
            assert False, "Debería fallar con 401"
        except Exception as ex:
            assert "401" in str(ex) or "incorrectos" in str(ex)
    assert_test("Módulo 1: Rechazo de credenciales incorrectas (401 Unauthorized)", t2)

    # 3. RBAC list users
    def t3():
        users = list_users(skip=0, limit=50, department=None, current_user=admin_user, db=db)
        assert len(users) >= 4
    assert_test("Módulo 1: Listado de usuarios con privilegios administrativos (RBAC)", t3)

    # 4. JML Joiner Lifecycle
    new_emp_id = None
    joiner_event_id = None
    def t4():
        nonlocal new_emp_id, joiner_event_id
        dept = db.query(Department).filter(Department.code == "TI").first()
        pos = db.query(Position).filter(Position.code == "DEV-SR").first()
        emp = Employee(
            employee_number="EMP-TEST-777",
            first_name="Roberto",
            last_name="Alvarez",
            email="roberto.alvarez@corp.local",
            national_id="DNI-7778899",
            department_id=dept.id,
            position_id=pos.id,
            status="PENDING_JOIN",
            hire_date=date.today()
        )
        db.add(emp)
        db.commit()
        db.refresh(emp)
        new_emp_id = emp.id

        ev_in = HREventCreate(
            event_type="JOINER",
            employee_id=emp.id,
            effective_date=date.today(),
            source="HR_PORTAL"
        )
        ev = create_hr_event(ev_in, hr_user, db)
        joiner_event_id = ev.id

        exec_res = execute_hr_event(ev.id, admin_user, db, direct=True)
        assert exec_res.status == "SUCCESS"
        assert len(exec_res.steps) >= 3

        db.refresh(emp)
        assert emp.status == "ACTIVE"
        accounts = db.query(Account).filter(Account.employee_id == emp.id).all()
        assert len(accounts) >= 3
    assert_test("Módulo 4: Ciclo JOINER automatizado (Aprovisionamiento Entra ID, AD, GW)", t4)

    # 5. JML Idempotency check
    def t5():
        dup_exec = execute_hr_event(joiner_event_id, admin_user, db, direct=True)
        assert dup_exec.status == "SUCCESS"
    assert_test("Módulo 4: Garantía de Idempotencia en eventos Joiner duplicados", t5)

    # 6. JML Mover Lifecycle
    def t6():
        fin_dept = db.query(Department).filter(Department.code == "FIN").first()
        fin_pos = db.query(Position).filter(Position.code == "FIN-ACCOUNTANT").first()
        ev_in = HREventCreate(
            event_type="MOVER",
            employee_id=new_emp_id,
            effective_date=date.today(),
            payload={"target_department_id": fin_dept.id, "target_position_id": fin_pos.id}
        )
        ev = create_hr_event(ev_in, hr_user, db)
        exec_res = execute_hr_event(ev.id, admin_user, db, direct=True)
        assert exec_res.status == "SUCCESS"

        emp = db.query(Employee).filter(Employee.id == new_emp_id).first()
        assert emp.department_id == fin_dept.id
    assert_test("Módulo 5: Ciclo MOVER diferencial (Revocación obsoleta y asignación objetivo)", t6)

    # 7. JML Leaver Lifecycle
    def t7():
        ev_in = HREventCreate(
            event_type="LEAVER",
            employee_id=new_emp_id,
            effective_date=date.today()
        )
        ev = create_hr_event(ev_in, hr_user, db)
        exec_res = execute_hr_event(ev.id, admin_user, db, direct=True)
        assert exec_res.status == "SUCCESS"

        emp = db.query(Employee).filter(Employee.id == new_emp_id).first()
        assert emp.status == "TERMINATED"
        accounts = db.query(Account).filter(Account.employee_id == new_emp_id).all()
        for a in accounts:
            assert a.status == "SUSPENDED"
    assert_test("Módulo 6: Ciclo LEAVER (Revocación de tokens y deshabilitación no destructiva)", t7)

    # 8. Approvals & SoD
    def t8():
        app_in = ApprovalCreate(
            request_type="PRIVILEGED_ACCESS",
            title="Solicitud Rol de Seguridad",
            justification="Auditoría ISO 27001"
        )
        app_req = create_approval_request(app_in, hr_user, db)
        assert app_req.status == "PENDING"

        # Prevent self approval
        try:
            decide_approval(app_req.id, ApprovalDecision(decision="APPROVED", reason="Auto"), hr_user, db)
            assert False, "Autoaprobación no debe permitirse"
        except Exception as e:
            assert "Segregación" in str(e) or "403" in str(e)

        # Legitimate approval
        approved = decide_approval(app_req.id, ApprovalDecision(decision="APPROVED", reason="Ticket OK"), admin_user, db)
        assert approved.status == "APPROVED"
    assert_test("Módulo 11: Aprobaciones y Prevención de Autoaprobación (Segregación de Funciones)", t8)

    # 9. Reconciliation
    def t9():
        res = trigger_reconciliation(admin_user, db)
        assert res["orphan_accounts_count"] >= 1
    assert_test("Módulo 8 & 9: Conciliación periódica de cuentas huérfanas y accesos residuales", t9)

    # 10. Audit navigation tracking
    def t10():
        nav_in = ModuleAccessLogCreate(module_name="dashboard", action="ENTER", duration_seconds=0)
        nav_res = record_navigation_access(nav_in, req, admin_user, db)
        assert nav_res.module_name == "dashboard"
        logs = get_audit_logs(skip=0, limit=10, action=None, resource=None, user_id=None, current_user=admin_user, db=db)
        assert len(logs) > 0
    assert_test("Módulo 9: Bitácora de navegación por módulos y auditoría de sesiones", t10)

    # 11. Reports (PDF, Word, Excel)
    def t11():
        r_pdf = generate_report(ReportGenerationRequest(report_type="JML_EXECUTIVE", file_format="PDF"), admin_user, db)
        assert os.path.exists(r_pdf["file_path"])
        assert r_pdf["file_size_bytes"] > 0

        r_docx = generate_report(ReportGenerationRequest(report_type="ORPHAN_ACCOUNTS", file_format="DOCX"), admin_user, db)
        assert os.path.exists(r_docx["file_path"])

        r_xlsx = generate_report(ReportGenerationRequest(report_type="SLA_METRICS", file_format="XLSX"), admin_user, db)
        assert os.path.exists(r_xlsx["file_path"])
    assert_test("Módulo 12: Generación de reportes ejecutivos descargables (PDF, Word, Excel)", t11)

    # 12. AI Security & Guardrails
    def t12():
        anom = detect_anomalies(AIAnomalyDetectionRequest(window_days=30), admin_user, db)
        assert "anomalies" in anom.model_dump()
        assert "disclaimer" in anom.model_dump()

        qa = query_assistant(AIAssistantQueryRequest(query="¿Cuáles son los controles de ISO 27001 aplicados?"), admin_user)
        assert "ISO/IEC 27001" in qa.answer
        assert len(qa.citations) > 0
    assert_test("Módulo 13: Asistente IA para detección de anomalías y RAG con salvaguardas", t12)

    db.close()
    print("\n" + "=" * 70, flush=True)
    print(f"[3/3] RESUMEN FINAL: {passed} PRUEBAS PASADAS, {failed} FALLIDAS", flush=True)
    print("=" * 70, flush=True)

    if os.path.exists(TEST_DB_FILE):
        try:
            os.remove(TEST_DB_FILE)
        except Exception:
            pass

    return failed == 0

if __name__ == "__main__":
    success = run_suite()
    sys.exit(0 if success else 1)

