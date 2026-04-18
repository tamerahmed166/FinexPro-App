import os
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from database.base import Base
from database.engine_factory import create_db_engine

# Define paths relative to the backend root
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
COMPANIES_DIR = DATA_DIR / "companies"

COMPANIES_DIR.mkdir(parents=True, exist_ok=True)

TENANT_SCHEMA_PREFIX = "tenant_"


def _tenant_database_url() -> str:
    from core.config import settings

    return (getattr(settings, "TENANT_DATABASE_URL", None) or "").strip()


def _tenant_table_list():
    from models.audit import AuditLog
    from models.bank import Bank
    from models.bank_cash_flow import BankCashFlow
    from models.cheque import Cheque, ChequeBook
    from models.invoice import Invoice, Payment
    from models.supplier import Supplier

    return [
        Bank.__table__,
        Supplier.__table__,
        ChequeBook.__table__,
        Cheque.__table__,
        BankCashFlow.__table__,
        AuditLog.__table__,
        Invoice.__table__,
        Payment.__table__,
    ]


def _ensure_sqlite_tenant_schema(engine, company_id: int) -> None:
    """يضمن جداول المستأجر بعد الترقية من نسخ قديمة (جداول ناقصة)."""
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE IF NOT EXISTS companies (id INTEGER PRIMARY KEY)"))
        conn.execute(
            text("INSERT OR IGNORE INTO companies (id) VALUES (:cid)"),
            {"cid": company_id},
        )
    Base.metadata.create_all(bind=engine, tables=_tenant_table_list())


class TenantManager:
    """
    Manages dynamic connections to individual company databases (Layer 3).
    SQLite: ملف company_{id}.db
    PostgreSQL: قاعدة واحدة + schema لكل شركة tenant_{id}
    """

    _engines = {}
    _sqlite_schema_ok = set()

    @staticmethod
    def get_db_path(company_id: int) -> Path:
        return COMPANIES_DIR / f"company_{company_id}.db"

    @staticmethod
    def get_sqlite_url(company_id: int) -> str:
        db_path = TenantManager.get_db_path(company_id)
        return f"sqlite:///{db_path.as_posix()}"

    @staticmethod
    def get_storage_label(company_id: int) -> str:
        """قيمة مناسبة لحقل company.db_file_path (ملف SQLite أو وسيط PostgreSQL)."""
        url = _tenant_database_url()
        if url.lower().startswith("postgresql"):
            return f"pg:{TENANT_SCHEMA_PREFIX}{company_id}"
        return str(TenantManager.get_db_path(company_id).as_posix())

    @classmethod
    def get_engine(cls, company_id: int):
        url = _tenant_database_url()
        if url.lower().startswith("postgresql"):
            key = f"pg:{url}"
            if key not in cls._engines:
                cls._engines[key] = create_db_engine(url)
            return cls._engines[key]

        surl = cls.get_sqlite_url(company_id)
        if surl not in cls._engines:
            eng = create_db_engine(surl)
            from database.migrations import migrate_sqlite_schema

            migrate_sqlite_schema(eng)
            cls._engines[surl] = eng
        mark = (surl, company_id)
        if mark not in cls._sqlite_schema_ok:
            _ensure_sqlite_tenant_schema(cls._engines[surl], company_id)
            cls._sqlite_schema_ok.add(mark)
        return cls._engines[surl]

    @classmethod
    def reset_sqlite_engine(cls, company_id: int) -> None:
        """
        مهم قبل/بعد استبدال ملف SQLite يدوياً (مثل restore backup).
        """
        surl = cls.get_sqlite_url(company_id)
        eng = cls._engines.pop(surl, None)
        if eng is not None:
            try:
                eng.dispose()
            except Exception:
                pass
        cls._sqlite_schema_ok = {m for m in cls._sqlite_schema_ok if m[0] != surl}

    @classmethod
    def get_db_session(cls, company_id: int) -> Session:
        url = _tenant_database_url()
        engine = cls.get_engine(company_id)
        if url.lower().startswith("postgresql"):
            schema = f"{TENANT_SCHEMA_PREFIX}{company_id}"
            SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
            sess = SessionLocal()
            sess.execute(text(f'SET search_path TO "{schema}", public'))
            return sess
        return sessionmaker(autocommit=False, autoflush=False, bind=engine)()

    @classmethod
    def init_tenant_db(cls, company_id: int):
        """
        Creates all tables for a specific company database.
        This is called when a new company is registered.
        """
        url = _tenant_database_url()
        engine = cls.get_engine(company_id)

        tenant_tables = _tenant_table_list()

        if url.lower().startswith("postgresql"):
            schema = f"{TENANT_SCHEMA_PREFIX}{company_id}"
            with engine.begin() as conn:
                conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema}"'))
                conn.execute(
                    text(
                        f'CREATE TABLE IF NOT EXISTS "{schema}".companies (id INTEGER PRIMARY KEY)'
                    )
                )
                conn.execute(
                    text(
                        f'INSERT INTO "{schema}".companies (id) VALUES (:cid) '
                        f"ON CONFLICT (id) DO NOTHING"
                    ),
                    {"cid": company_id},
                )
            Base.metadata.create_all(bind=engine, tables=tenant_tables, schema=schema)
            print(f"[tenant] ✓ PostgreSQL schema {schema} initialized")
            return

        _ensure_sqlite_tenant_schema(engine, company_id)
        print(f"[tenant] ✓ Database initialized for company_{company_id}.db")


def get_tenant_db(company_id: int) -> Generator[Session, None, None]:
    """
    Dependency to get a session for a specific company.
    """
    db = TenantManager.get_db_session(company_id)
    try:
        yield db
    finally:
        db.close()
