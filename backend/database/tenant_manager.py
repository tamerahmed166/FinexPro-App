import os
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from database.base import Base

# Define paths relative to the backend root
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
COMPANIES_DIR = DATA_DIR / "companies"

COMPANIES_DIR.mkdir(parents=True, exist_ok=True)

class TenantManager:
    """
    Manages dynamic connections to individual company databases (Layer 3).
    """
    _engines = {}

    @staticmethod
    def get_db_path(company_id: int) -> Path:
        return COMPANIES_DIR / f"company_{company_id}.db"

    @classmethod
    def get_engine(cls, company_id: int):
        db_path = cls.get_db_path(company_id)
        url = f"sqlite:///{db_path.as_posix()}"
        if url not in cls._engines:
            cls._engines[url] = create_engine(
                url, 
                connect_args={"check_same_thread": False}
            )
        return cls._engines[url]

    @classmethod
    def get_db_session(cls, company_id: int) -> Session:
        engine = cls.get_engine(company_id)
        return sessionmaker(autocommit=False, autoflush=False, bind=engine)()

    @classmethod
    def init_tenant_db(cls, company_id: int):
        """
        Creates all tables for a specific company database.
        This is called when a new company is registered.
        """
        engine = cls.get_engine(company_id)
        
        # Import models inside to avoid circular imports during startup
        from models.bank import Bank
        from models.supplier import Supplier
        from models.cheque import Cheque
        from models.audit import AuditLog
        from models.invoice import Invoice
        
        Base.metadata.create_all(bind=engine)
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
