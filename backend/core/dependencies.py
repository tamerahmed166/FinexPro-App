from typing import Generator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from core.security import decode_access_token
from registry_db import get_registry_db
from database.tenant_manager import TenantManager
from models.company import Company
from models.user import User

security = HTTPBearer()


def _normalize_role(role: str) -> str:
    return (role or "").strip().lower()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_registry_db),
) -> User:
    """
    يقرأ بيانات المستخدم من registry.db بناءً على التوكن.
    """
    payload = decode_access_token(credentials.credentials)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="غير مصرح",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_identifier = payload["sub"]
    username = payload.get("username")

    # Query user from Registry DB using Repository
    from repositories.user_repo import UserRepository
    repo = UserRepository()

    user = None
    try:
        user = repo.get_by_id(db, int(user_identifier))
    except (TypeError, ValueError):
        # Backward compatibility for older tokens where sub was username.
        pass

    if not user:
        lookup_username = username or str(user_identifier)
        user = repo.get_by_username(db, lookup_username)
    
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="المستخدم غير موجود")
    
    if user.status != "active":
         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="الحساب غير نشط")

    if not getattr(user, "is_platform_admin", None) or int(user.is_platform_admin or 0) != 1:
        if user.company_id:
            comp = db.query(Company).filter(Company.id == user.company_id).first()
            if comp and int(getattr(comp, "is_active", 1) or 0) != 1:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="تم تعطيل الشركة — يرجى الاتصال بإدارة المنصة",
                )
         
    return user


def require_platform_admin(current_user: User = Depends(get_current_user)) -> User:
    if int(getattr(current_user, "is_platform_admin", 0) or 0) != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="هذه العملية لمدير المنصة فقط",
        )
    return current_user

def get_db(
    current_user: User = Depends(get_current_user)
) -> Generator[Session, None, None]:
    """
    Dependency الرئيسية للعمليات التشغيلية.
    تحدد آلياً أي قاعدة بيانات شركة يتم الاتصال بها.
    """
    if int(getattr(current_user, "is_platform_admin", 0) or 0) == 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="حساب مدير المنصة لا يصل لبيانات التشغيل من هذه الواجهة",
        )
    company_id = current_user.company_id
    if not company_id:
        raise HTTPException(status_code=400, detail="المستخدم غير مرتبط بشركة")
    
    db = TenantManager.get_db_session(company_id)
    try:
        yield db
    finally:
        db.close()


def require_roles(*allowed_roles: str):
    normalized = {_normalize_role(role) for role in allowed_roles if role}

    def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.is_platform_admin:
            return current_user

        user_role = _normalize_role(current_user.role)
        # Backward compatibility for older seeded users.
        if current_user.role_id == 1 and "admin" in normalized:
            return current_user

        if user_role not in normalized:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="ليس لديك صلاحية لتنفيذ هذا الإجراء",
            )
        return current_user

    return dependency
