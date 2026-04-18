from typing import Optional

from fastapi import APIRouter, Body, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from starlette.responses import JSONResponse

from api.deps import get_current_user
from core.config import settings
from core.cookie_auth import attach_refresh_cookie, clear_refresh_cookie
from core.security import decode_refresh_token
from models.user import User
from registry_db import get_registry_db
from schemas.auth import RefreshRequest, RegisterRequest
from services.auth_service import AuthService
from services.refresh_token_service import (
    list_active_sessions,
    revoke_all_refresh_tokens_for_user,
    revoke_refresh_by_jti,
)

router = APIRouter()
_service = AuthService()


@router.post("/login")
async def login(
    request: Request,
    username: str,
    password: str,
    company_code: Optional[str] = None,
    db: Session = Depends(get_registry_db),
):
    ua = request.headers.get("user-agent")
    result = _service.login(db, username, password, company_code=company_code, user_agent=ua)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="اسم المستخدم أو كلمة المرور غير صحيحة",
        )
    refresh = result.pop("refresh_token", None)
    resp = JSONResponse(content=result)
    if refresh:
        attach_refresh_cookie(resp, refresh)
    return resp


@router.post("/refresh")
async def refresh_tokens(
    request: Request,
    db: Session = Depends(get_registry_db),
    payload: Optional[RefreshRequest] = Body(default=None),
):
    rt = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    if not rt and payload and payload.refresh_token:
        rt = payload.refresh_token
    if not rt:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="رمز التجديد غير صالح أو منتهٍ",
        )
    ua = request.headers.get("user-agent")
    result = _service.refresh_session(db, rt, user_agent=ua)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="رمز التجديد غير صالح أو منتهٍ",
        )
    refresh = result.pop("refresh_token", None)
    resp = JSONResponse(content=result)
    if refresh:
        attach_refresh_cookie(resp, refresh)
    return resp


@router.get("/sessions")
async def auth_sessions(
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_registry_db),
):
    current_jti = None
    rt = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    if rt:
        p = decode_refresh_token(rt)
        if p:
            current_jti = str(p.get("jti") or "")
    items = list_active_sessions(db, user.id)
    for s in items:
        s["is_current"] = bool(current_jti and str(s["jti"]) == current_jti)
        s["short_id"] = str(s["jti"])[-8:] if s.get("jti") else ""
    return {"sessions": items}


@router.delete("/sessions/{jti}")
async def revoke_session(
    jti: str,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_registry_db),
):
    ok = revoke_refresh_by_jti(db, user.id, jti)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="الجلسة غير موجودة")
    rt = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    if rt:
        p = decode_refresh_token(rt)
        if p and str(p.get("jti")) == str(jti):
            resp = JSONResponse(
                content={"message": "تم إلغاء الجلسة الحالية", "cleared_cookie": True}
            )
            clear_refresh_cookie(resp)
            return resp
    return {"message": "تم إلغاء الجلسة", "cleared_cookie": False}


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
async def logout(user: User = Depends(get_current_user), db: Session = Depends(get_registry_db)):
    revoke_all_refresh_tokens_for_user(db, user.id)
    resp = JSONResponse(content={"message": "تم تسجيل الخروج"})
    clear_refresh_cookie(resp)
    return resp
