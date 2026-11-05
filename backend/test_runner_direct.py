import os
import sys
import time
import traceback

backend_dir = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, backend_dir)

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# In-memory SQLite with StaticPool allows concurrent session access without file lock contention
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

from app.database import Base, get_db
import app.models
from app.main import app
from app.models.auth import User
from app.utils.seed_data import seed_database
from app.utils.security import create_access_token

def get_auth_headers_for(username: str, role_name: str, db):
    user = db.query(User).filter(User.username == username).first()
    perms = [p.code for p in user.roles[0].permissions] if user and user.roles else []
    token = create_access_token({
        "sub": username,
        "user_id": user.id if user else "test-user-id",
        "roles": [role_name],
        "permissions": perms
    })
    return {
        "Authorization": f"Bearer {token}",
        "x-session-id": f"sess_test_{username}"
    }

def run_all_tests():
    print("=" * 65, flush=True)
    print(" JML SECURITY PLATFORM - SUITE DE PRUEBAS AUTOMATIZADAS", flush=True)
    print("=" * 65, flush=True)

    # 1. Setup DB
    print("[1/3] Inicializando base de datos de pruebas y datos sintéticos...", flush=True)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    seed_database(db)
    db.commit()

    admin_h = get_auth_headers_for("admin", "Superadministrador", db)
    hr_h = get_auth_headers_for("rrhh_user", "Analista RR. HH.", db)
    it_h = get_auth_headers_for("operador_ti", "Operador TI", db)
    auditor_h = get_auth_headers_for("auditor_user", "Auditor", db)
    db.close()
    print("  -> Base de datos y parametrización RBAC inicializadas OK.\n", flush=True)

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    # Import test functions
    from tests.test_auth import (
        test_login_success, test_login_invalid_password,
        test_get_current_user_me, test_unauthenticated_request_rejected
    )
    from tests.test_rbac import (
        test_hr_analyst_cannot_create_user, test_admin_can_list_users
    )
    from tests.test_jml_workflows import test_joiner_mover_leaver_lifecycle
    from tests.test_approvals import test_approval_request_lifecycle
    from tests.test_reconciliation import test_reconciliation_detects_orphans_and_zombies
    from tests.test_audit_and_navigation import test_module_navigation_tracking
    from tests.test_reports import (
        test_generate_and_download_pdf_report, test_generate_docx_and_xlsx_reports
    )

    def test_jml_wrapper():
        sess = TestingSessionLocal()
        try:
            test_joiner_mover_leaver_lifecycle(client, admin_h, sess)
        finally:
            sess.close()

    test_cases = [
        ("Auth - Login Exitoso con JWT", lambda: test_login_success(client)),
        ("Auth - Rechazo de Contraseña Inválida", lambda: test_login_invalid_password(client)),
        ("Auth - Perfil /me con Token Válido", lambda: test_get_current_user_me(client, admin_h)),
        ("Auth - Bloqueo de Peticiones no Autenticadas", lambda: test_unauthenticated_request_rejected(client)),
        ("RBAC - Restricción de Creación de Usuarios a RR.HH.", lambda: test_hr_analyst_cannot_create_user(client, hr_h)),
        ("RBAC - Acceso Permitido a Administrador", lambda: test_admin_can_list_users(client, admin_h)),
        ("JML - Ciclo Completo JOINER -> MOVER -> LEAVER e Idempotencia", test_jml_wrapper),
        ("Aprobaciones - Prevención de Autoaprobación y Flujo Formal", lambda: test_approval_request_lifecycle(client, hr_h, admin_h)),
        ("Gobierno - Conciliación de Cuentas Huérfanas y Zombi", lambda: test_reconciliation_detects_orphans_and_zombies(client, admin_h)),
        ("Auditoría - Navegación y Correlación de Sesión de Módulos", lambda: test_module_navigation_tracking(client, admin_h)),
        ("Reportes - Generación y Descarga de Evidencia PDF", lambda: test_generate_and_download_pdf_report(client, admin_h)),
        ("Reportes - Generación de Reportes Word (.docx) y Excel (.xlsx)", lambda: test_generate_docx_and_xlsx_reports(client, admin_h))
    ]

    print("[2/3] Ejecutando casos de prueba funcionales:", flush=True)
    passed = 0
    failed = 0

    for idx, (name, test_fn) in enumerate(test_cases, start=1):
        start = time.time()
        try:
            test_fn()
            elapsed = time.time() - start
            print(f"  [{idx:02d}/{len(test_cases):02d}] PASS: {name} ({elapsed:.3f}s)", flush=True)
            passed += 1
        except Exception as e:
            elapsed = time.time() - start
            print(f"  [{idx:02d}/{len(test_cases):02d}] FAIL: {name} ({elapsed:.3f}s)", flush=True)
            print(f"         Error: {str(e)}", flush=True)
            traceback.print_exc()
            failed += 1

    app.dependency_overrides.clear()

    print("\n" + "=" * 65, flush=True)
    print(f"[3/3] RESUMEN DE PRUEBAS: {passed} PASADAS, {failed} FALLIDAS", flush=True)
    print("=" * 65, flush=True)

    return failed == 0

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
