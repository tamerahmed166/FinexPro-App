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
    from platform_db import platform_engine, init_platform_db
    from registry_db import registry_engine, init_registry_db
    
    # تهيئة المنصة (RBAC)
    init_platform_db(platform_engine)
    
    # تهيئة السجل (Companies/Users)
    init_registry_db(registry_engine)
    
    print("[db] ✓ Platform & Registry initialized.")
