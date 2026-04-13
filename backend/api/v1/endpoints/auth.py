from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from registry_db import get_registry_db
from schemas.auth import RegisterRequest
from services.auth_service import AuthService

router = APIRouter()
_service = AuthService()


@router.post("/login")
async def login(username: str, password: str, db: Session = Depends(get_registry_db)):
    result = _service.login(db, username, password)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="اسم المستخدم أو كلمة المرور غير صحيحة",
        )
    return result


@router.post("/register")
async def register(
    payload: RegisterRequest,
    db: Session = Depends(get_registry_db),
):
    tax_number = payload.tax_number or payload.tax_id
    if not tax_number:
        raise HTTPException(status_code=422, detail="يرجى إدخال الرقم الضريبي")

    full_name = payload.full_name or payload.username
    ok, data = _service.register(
        db,
        payload.company_name,
        tax_number,
        payload.username,
        payload.password,
        full_name,
        payload.email,
    )
    if not ok:
        if data == "tax_exists":
            raise HTTPException(status_code=400, detail="الرقم الضريبي مسجل مسبقاً")
        raise HTTPException(status_code=400, detail="اسم المستخدم موجود بالفعل")
    return data


@router.post("/logout")
async def logout():
    return {"message": "تم تسجيل الخروج"}
