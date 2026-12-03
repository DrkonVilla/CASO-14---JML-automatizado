from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

db_url = settings.DATABASE_URL
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
if db_url.startswith("postgresql://"):
    try:
        import psycopg  # noqa
    except ImportError:
        db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)

# Engine configuration with support for PostgreSQL and SQLite fallback
connect_args = {}
if db_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
else:
    # Set short connect timeout for PostgreSQL so fallback to SQLite is fast when running outside Docker
    connect_args = {"connect_timeout": 3}

try:
    engine = create_engine(
        db_url,
        connect_args=connect_args,
        pool_pre_ping=True
    )
    # Test connection if PostgreSQL
    if not db_url.startswith("sqlite"):
        with engine.connect() as test_conn:
            pass
except Exception as e:
    # Fallback to local SQLite when PostgreSQL host is not reachable outside Docker
    db_url = "sqlite:///./jml_platform.db"
    connect_args = {"check_same_thread": False}
    engine = create_engine(
        db_url,
        connect_args=connect_args
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

