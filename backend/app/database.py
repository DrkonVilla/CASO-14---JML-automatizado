from urllib.parse import quote
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings
from app.utils.logger import logger


def _normalize_database_url(raw_url: str) -> str:
    """
    Normalizes PostgreSQL URLs for Render/Neon/Cloud SQL:
    1. Converts legacy 'postgres://' to 'postgresql://'.
    2. Safely percent-encodes special characters (such as '#', '<', '^', '{', '@')
       inside the password so SQLAlchemy/urllib never misparses the host or fragment.
    3. Selects psycopg2 driver when psycopg v3 is not installed.
    """
    url = (raw_url or "").strip()
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)

    if url.startswith("postgresql"):
        scheme_sep = url.find("://")
        if scheme_sep != -1:
            scheme = url[:scheme_sep]
            rest = url[scheme_sep + 3:]
            # Split at the LAST '@' before the first '/' so '@' or '#' in password won't break parsing
            slash_idx = rest.find("/")
            authority = rest if slash_idx == -1 else rest[:slash_idx]
            path_part = "" if slash_idx == -1 else rest[slash_idx:]

            if "@" in authority:
                userinfo, hostport = authority.rsplit("@", 1)
                if ":" in userinfo:
                    user, password = userinfo.split(":", 1)
                    # Only encode if raw special chars are present (avoid double-encoding %23 etc.)
                    if any(ch in password for ch in "#<>^{}[]\\|?/@: "):
                        password = quote(password, safe="")
                    userinfo = f"{user}:{password}"
                url = f"{scheme}://{userinfo}@{hostport}{path_part}"

        if url.startswith("postgresql://"):
            try:
                import psycopg  # noqa
            except ImportError:
                url = url.replace("postgresql://", "postgresql+psycopg2://", 1)

    return url


db_url = _normalize_database_url(settings.DATABASE_URL)

# Engine configuration with support for external PostgreSQL and local SQLite fallback
connect_args = {}
if db_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
else:
    connect_args = {"connect_timeout": 10}

try:
    engine = create_engine(
        db_url,
        connect_args=connect_args,
        pool_pre_ping=True,
        pool_recycle=300,
    )
    if not db_url.startswith("sqlite"):
        with engine.connect() as test_conn:
            pass
        logger.info("Conexión exitosa a PostgreSQL externo.")
except Exception as e:
    logger.warning(f"No se pudo conectar a PostgreSQL ({e}); usando SQLite local de respaldo.")
    db_url = "sqlite:///./jml_platform.db"
    connect_args = {"check_same_thread": False}
    engine = create_engine(
        db_url,
        connect_args=connect_args,
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
