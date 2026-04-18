from typing import Generator
from fastapi import Depends
from sqlalchemy.orm import Session
from registry_db import get_registry_db
from platform_db import get_platform_db
from database.tenant_manager import TenantManager

def get_db(company_id: int) -> Generator[Session, None, None]:
    """
    يوفر جلسة اتصال لقاعدة بيانات شركة معينة.
    يُستخدم عادة من خلال Dependency Injection بعد معرفة هوية الشركة.
    """
    db = TenantManager.get_db_session(company_id)
    try:
        yield db
    finally:
        db.close()

def init_db() -> None:
    """
    تهيئ قواعد البيانات الأساسية (المنصة والسجل).
    ملاحظة: قواعد بيانات الشركات تُنشأ عند التسجيل.
    """
    from core.config import settings
    from database.engine_factory import create_db_engine
    from platform_db import init_platform_db
    from registry_db import init_registry_db

    main_engine = None
    du = (settings.DATABASE_URL or "").strip()
    if not du:
        du = (settings.REGISTRY_DATABASE_URL or "").strip()
    if du.lower().startswith("sqlite"):
        try:
            main_engine = create_db_engine(du)
        except Exception as exc:
            print(f"[db] تحذير: لم يُحمّل finexpro.db للمزامنة الأولية — {exc}")
    elif du.lower().startswith("postgresql"):
        try:
            main_engine = create_db_engine(du)
        except Exception as exc:
            print(f"[db] تحذير: اتصال PostgreSQL للمزامنة الأولية — {exc}")

    # ترقية مخطط SQLite القديم (مثل chequepro.db) قبل مزامنة registry — وإلا يفشل SELECT
    if main_engine is not None:
        try:
            from database.migrations import migrate_sqlite_schema

            migrate_sqlite_schema(main_engine)
        except Exception as exc:
            print(f"[db] تحذير: migrate_sqlite_schema — {exc}")

    init_platform_db(main_engine)
    init_registry_db(main_engine)

    print("[db] ✓ Platform & Registry initialized.")
