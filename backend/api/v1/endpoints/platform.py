"""
إدارة المنصة — مدير المنصة فقط (إنشاء مرة واحدة من الإعدادات + CRUD شركات/مستخدمين).
"""

from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.company_code import generate_unique_company_code
from core.dependencies import get_current_user, require_platform_admin
from core.security import hash_password
from database.tenant_manager import TenantManager
from models.company import Company
from models.user import User
from registry_db import get_registry_db
from schemas.platform import (
    BootstrapPlatformAdminRequest,
    PlatformCompanyCreate,
    PlatformCompanyUpdate,
    PlatformUserCreate,
    PlatformUserUpdate,
)

router = APIRouter()


def _role_from_id(role_id: int) -> str:
    mapping = {1: "admin", 2: "manager", 3: "viewer"}
    return mapping.get(role_id, "viewer")


def _platform_admin_exists(db: Session) -> bool:
    return (
        db.query(User).filter(User.is_platform_admin == 1).first() is not None
    )


def _normalize_role(role: str) -> str:
    return (role or "").strip().lower()


@router.get("/bootstrap-status")
def bootstrap_status(
    db: Session = Depends(get_registry_db),
    _: User = Depends(get_current_user),
):
    return {"needs_bootstrap": not _platform_admin_exists(db)}


@router.post("/bootstrap")
def bootstrap_platform_admin(
    payload: BootstrapPlatformAdminRequest,
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(get_current_user),
):
    """
    مرة واحدة — يُنشئ مدير المنصة. يُسمح لمدير شركة (admin) فقط عندما لا يوجد مدير منصة بعد.
    """
    if int(getattr(current_user, "is_platform_admin", 0) or 0) == 1:
        raise HTTPException(status_code=400, detail="أنت مدير منصة بالفعل")
    if _normalize_role(current_user.role) != "admin":
        raise HTTPException(status_code=403, detail="ليس لديك صلاحية تهيئة مدير المنصة")
    if _platform_admin_exists(db):
        raise HTTPException(status_code=400, detail="تم إنشاء مدير المنصة مسبقاً")

    if db.query(User).filter(User.username == payload.username, User.is_platform_admin == 1).first():
        raise HTTPException(status_code=400, detail="اسم مستخدم مدير المنصة موجود مسبقاً")

    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        email=payload.email,
        role="platform_admin",
        role_id=0,
        company_id=None,
        status="active",
        is_active=1,
        is_platform_admin=1,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "تم إنشاء مدير المنصة", "user_id": user.id}


@router.get("/companies")
def list_companies(
    db: Session = Depends(get_registry_db),
    _: User = Depends(require_platform_admin),
):
    rows = db.query(Company).order_by(Company.id.asc()).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "tax_number": c.tax_number,
            "company_code": getattr(c, "company_code", None),
            "currency": c.currency,
            "is_active": int(getattr(c, "is_active", 1) or 0),
            "db_file_path": getattr(c, "db_file_path", None),
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }
        for c in rows
    ]


@router.post("/companies")
def create_company(
    payload: PlatformCompanyCreate,
    db: Session = Depends(get_registry_db),
    _: User = Depends(require_platform_admin),
):
    if db.query(Company).filter(Company.tax_number == payload.tax_number).first():
        raise HTTPException(status_code=400, detail="الرقم الضريبي مسجل مسبقاً")

    company = Company(
        name=payload.name,
        tax_number=payload.tax_number,
        currency=payload.currency or "EGP",
        is_active=1,
    )
    db.add(company)
    db.flush()
    company.company_code = generate_unique_company_code(db)
    db.flush()

    try:
        TenantManager.init_tenant_db(company.id)
        company.db_file_path = str(TenantManager.get_db_path(company.id))
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"فشل تهيئة قاعدة الشركة: {exc}") from exc

    admin_id = None
    if payload.admin_username and payload.admin_password:
        if (
            db.query(User)
            .filter(User.company_id == company.id, User.username == payload.admin_username)
            .first()
        ):
            db.rollback()
            raise HTTPException(status_code=400, detail="اسم مستخدم المسؤول موجود مسبقاً لهذه الشركة")
        admin = User(
            username=payload.admin_username,
            password_hash=hash_password(payload.admin_password),
            full_name=payload.admin_full_name or payload.admin_username,
            email=None,
            role="admin",
            role_id=1,
            company_id=company.id,
            status="active",
            is_active=1,
            is_platform_admin=0,
        )
        db.add(admin)
        db.flush()
        admin_id = admin.id

    db.commit()
    db.refresh(company)
    return {
        "company_id": company.id,
        "admin_user_id": admin_id,
        "company_code": company.company_code,
    }


@router.patch("/companies/{company_id}")
def update_company(
    company_id: int,
    payload: PlatformCompanyUpdate,
    db: Session = Depends(get_registry_db),
    _: User = Depends(require_platform_admin),
):
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="الشركة غير موجودة")
    if payload.name is not None:
        company.name = payload.name
    if payload.tax_number is not None:
        other = (
            db.query(Company)
            .filter(Company.tax_number == payload.tax_number, Company.id != company_id)
            .first()
        )
        if other:
            raise HTTPException(status_code=400, detail="الرقم الضريبي مستخدم لشركة أخرى")
        company.tax_number = payload.tax_number
    if payload.is_active is not None:
        company.is_active = payload.is_active
    db.commit()
    return {"message": "تم تحديث الشركة"}


@router.delete("/companies/{company_id}")
def delete_company(
    company_id: int,
    db: Session = Depends(get_registry_db),
    _: User = Depends(require_platform_admin),
):
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="الشركة غير موجودة")

    db.query(User).filter(User.company_id == company_id).delete()
    db.delete(company)
    db.commit()

    path = TenantManager.get_db_path(company_id)
    try:
        if Path(path).exists():
            Path(path).unlink()
    except OSError:
        pass

    return {"message": "تم حذف الشركة وبياناتها"}


@router.get("/users")
def list_platform_users(
    company_id: Optional[int] = None,
    db: Session = Depends(get_registry_db),
    _: User = Depends(require_platform_admin),
):
    q = db.query(User).filter(User.is_platform_admin == 0)
    if company_id is not None:
        q = q.filter(User.company_id == company_id)
    users = q.order_by(User.id.asc()).all()
    return [
        {
            "id": u.id,
            "username": u.username,
            "full_name": u.full_name,
            "email": u.email,
            "role": u.role,
            "role_id": u.role_id,
            "company_id": u.company_id,
            "status": u.status,
            "is_active": int(getattr(u, "is_active", 1) or 0),
        }
        for u in users
    ]


@router.post("/users")
def create_platform_user(
    payload: PlatformUserCreate,
    db: Session = Depends(get_registry_db),
    _: User = Depends(require_platform_admin),
):
    company = db.query(Company).filter(Company.id == payload.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="الشركة غير موجودة")
    if (
        db.query(User)
        .filter(User.company_id == payload.company_id, User.username == payload.username)
        .first()
    ):
        raise HTTPException(status_code=400, detail="اسم المستخدم مستخدم مسبقاً في هذه الشركة")

    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
        email=payload.email,
        role=_role_from_id(payload.role_id),
        role_id=payload.role_id,
        company_id=payload.company_id,
        status="active",
        is_active=1,
        is_platform_admin=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "username": user.username}


@router.put("/users/{user_id}")
def update_platform_user(
    user_id: int,
    payload: PlatformUserUpdate,
    db: Session = Depends(get_registry_db),
    _: User = Depends(require_platform_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    if int(getattr(user, "is_platform_admin", 0) or 0) == 1:
        raise HTTPException(status_code=400, detail="لا يمكن تعديل مدير المنصة من هنا")

    if payload.username is not None:
        clash = (
            db.query(User)
            .filter(
                User.company_id == user.company_id,
                User.username == payload.username,
                User.id != user_id,
            )
            .first()
        )
        if clash:
            raise HTTPException(status_code=400, detail="اسم المستخدم موجود مسبقاً")
        user.username = payload.username
    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.email is not None:
        user.email = payload.email
    if payload.role_id is not None:
        user.role_id = payload.role_id
        user.role = _role_from_id(payload.role_id)
    if payload.status is not None:
        user.status = payload.status
    if payload.is_active is not None:
        user.is_active = payload.is_active
    db.commit()
    return {"message": "تم تحديث المستخدم"}


@router.delete("/users/{user_id}")
def delete_platform_user(
    user_id: int,
    db: Session = Depends(get_registry_db),
    _: User = Depends(require_platform_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    if int(getattr(user, "is_platform_admin", 0) or 0) == 1:
        raise HTTPException(status_code=400, detail="لا يمكن حذف مدير المنصة")

    db.delete(user)
    db.commit()
    return {"message": "تم حذف المستخدم"}
