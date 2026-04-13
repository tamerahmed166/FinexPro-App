from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.deps import require_roles
from core.security import hash_password
from models.user import User
from registry_db import get_registry_db

router = APIRouter()


def _role_from_id(role_id: int) -> str:
    mapping = {1: "admin", 2: "manager", 3: "viewer"}
    return mapping.get(role_id, "viewer")


@router.get("")
async def get_users(
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin")),
):
    users = db.query(User).filter(User.company_id == current_user.company_id).all()
    return [
        {
            "id": u.id,
            "username": u.username,
            "full_name": u.full_name,
            "email": u.email,
            "role": u.role,
            "status": u.status,
        }
        for u in users
    ]


@router.post("")
async def create_user(
    username: str,
    password: str,
    full_name: str,
    email: Optional[str] = None,
    role_id: int = 1,
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin")),
):
    existing = (
        db.query(User)
        .filter(User.username == username, User.company_id == current_user.company_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="اسم المستخدم موجود بالفعل")

    user = User(
        username=username,
        password_hash=hash_password(password),
        full_name=full_name,
        email=email,
        role=_role_from_id(role_id),
        role_id=role_id,
        company_id=current_user.company_id,
        status="active",
        is_active=1,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "username": user.username}


@router.put("/{user_id}")
async def update_user(
    user_id: int,
    username: str,
    full_name: str,
    role_id: int,
    status: str,
    email: Optional[str] = None,
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin")),
):
    user = db.query(User).filter(User.id == user_id, User.company_id == current_user.company_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    user.username = username
    user.full_name = full_name
    user.email = email
    user.role = _role_from_id(role_id)
    user.role_id = role_id
    user.status = status
    db.commit()
    return {"message": "تم تحديث المستخدم"}


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin")),
):
    user = db.query(User).filter(User.id == user_id, User.company_id == current_user.company_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="لا يمكن حذف المستخدم الحالي")
    db.delete(user)
    db.commit()
    return {"message": "تم حذف المستخدم"}
