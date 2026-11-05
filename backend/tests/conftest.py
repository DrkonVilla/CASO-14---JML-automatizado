import pytest
import os
import sys

# Add backend directory to sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, backend_dir)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
import app.models  # Ensure ALL models are registered in Base.metadata
from app.models.auth import User
from app.main import app
from app.utils.seed_data import seed_database
from app.utils.security import create_access_token

TEST_DB_FILE = os.path.join(backend_dir, "test_jml_suite.db")
TEST_DATABASE_URL = f"sqlite:///{TEST_DB_FILE}"

if os.path.exists(TEST_DB_FILE):
    try:
        os.remove(TEST_DB_FILE)
    except Exception:
        pass

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create all tables once and seed
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
_seed_db = TestingSessionLocal()
seed_database(_seed_db)
_seed_db.close()

@pytest.fixture(scope="function")
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

def get_auth_headers_for(username: str, role_name: str, db: TestingSessionLocal):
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

@pytest.fixture
def admin_headers(db_session):
    return get_auth_headers_for("admin", "Superadministrador", db_session)

@pytest.fixture
def hr_headers(db_session):
    return get_auth_headers_for("rrhh_user", "Analista RR. HH.", db_session)

@pytest.fixture
def it_headers(db_session):
    return get_auth_headers_for("operador_ti", "Operador TI", db_session)

@pytest.fixture
def auditor_headers(db_session):
    return get_auth_headers_for("auditor_user", "Auditor", db_session)
