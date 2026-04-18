from __future__ import annotations

import time
import uuid
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, List, Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

from core.config import settings
from core.security import create_refresh_token, decode_refresh_token
from models.user import User
from repositories.user_repo import UserRepository

TokenResultBuilder = Callable[[Session, User], Dict[str, Any]]


def _dt_str(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def _parse_expiry(value: Any) -> datetime:
    if value is None:
        return datetime.utcfromtimestamp(0)
    if isinstance(value, datetime):
        return value.replace(tzinfo=None) if value.tzinfo else value
    s = str(value)[:19]
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def _get_row_by_jti(db: Session, jti: str) -> Optional[Dict[str, Any]]:
    res = db.execute(
        text(
            """
            SELECT jti, user_id, family_id, expires_at, revoked_at
            FROM refresh_tokens
            WHERE jti = :jti
            """
        ),
        {"jti": jti},
    )
    row = res.fetchone()
    if not row:
        return None
    return {
        "jti": row[0],
        "user_id": int(row[1]),
        "family_id": row[2],
        "expires_at": row[3],
        "revoked_at": row[4],
    }


def issue_new_refresh_token(db: Session, user_id: int, user_agent: Optional[str] = None) -> str:
    """يسجّل رمز تجديد جديداً (عائلة جديدة) ويعيد JWT."""
    family_id = str(uuid.uuid4())
    jti = str(uuid.uuid4())
    delta = timedelta(days=int(settings.REFRESH_TOKEN_EXPIRE_DAYS))
    exp_dt = datetime.utcnow() + delta
    expire_ts = int(exp_dt.timestamp())
    ua = (user_agent or "")[:500] or None
    db.execute(
        text(
            """
            INSERT INTO refresh_tokens (jti, user_id, family_id, expires_at, user_agent)
            VALUES (:jti, :uid, :fam, :exp, :ua)
            """
        ),
        {"jti": jti, "uid": user_id, "fam": family_id, "exp": _dt_str(exp_dt), "ua": ua},
    )
    db.commit()
    return create_refresh_token(user_id, jti, family_id, expire_ts=expire_ts)


def revoke_all_refresh_tokens_for_user(db: Session, user_id: int) -> None:
    now = datetime.utcnow()
    db.execute(
        text(
            """
            UPDATE refresh_tokens
            SET revoked_at = :ts
            WHERE user_id = :uid AND revoked_at IS NULL
            """
        ),
        {"uid": user_id, "ts": now},
    )
    db.commit()


def _revoke_family(db: Session, family_id: str) -> None:
    now = datetime.utcnow()
    db.execute(
        text(
            """
            UPDATE refresh_tokens
            SET revoked_at = :ts
            WHERE family_id = :fam
            """
        ),
        {"fam": family_id, "ts": now},
    )


def list_active_sessions(db: Session, user_id: int) -> List[Dict[str, Any]]:
    """جلسات التجديد النشطة (غير المسحوبة وغير المنتهية)."""
    res = db.execute(
        text(
            """
            SELECT jti, created_at, expires_at, COALESCE(user_agent, '') AS ua
            FROM refresh_tokens
            WHERE user_id = :uid AND revoked_at IS NULL
            ORDER BY id DESC
            """
        ),
        {"uid": user_id},
    )
    out: List[Dict[str, Any]] = []
    now = datetime.utcnow()
    for row in res.fetchall() or []:
        jti, created, exp_raw, ua = row[0], row[1], row[2], row[3]
        try:
            exp_dt = _parse_expiry(exp_raw)
        except Exception:
            continue
        if now > exp_dt:
            continue
        out.append(
            {
                "jti": jti,
                "created_at": str(created)[:19] if created else None,
                "expires_at": str(exp_raw)[:19] if exp_raw else None,
                "user_agent": (ua or "—")[:500],
            }
        )
    return out


def revoke_refresh_by_jti(db: Session, user_id: int, jti: str) -> bool:
    row = _get_row_by_jti(db, jti)
    if not row or int(row["user_id"]) != int(user_id):
        return False
    if row["revoked_at"] is not None:
        return True
    _revoke_single(db, jti)
    db.commit()
    return True


def _revoke_single(db: Session, jti: str) -> None:
    now = datetime.utcnow()
    db.execute(
        text(
            """
            UPDATE refresh_tokens
            SET revoked_at = :ts
            WHERE jti = :jti AND revoked_at IS NULL
            """
        ),
        {"jti": jti, "ts": now},
    )


def rotate_refresh_token(
    db: Session,
    refresh_token_str: str,
    build_result: TokenResultBuilder,
    user_agent: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """
    يتحقق من الرمز في الجدول، يطبّق دوران الرموز، ويعيد حمولة مماثلة لتسجيل الدخول.
    عند إعادة استخدام رمز مسحوب: يُعمّد سحب العائلة بالكامل (إبطال الجلسة).
    """
    payload = decode_refresh_token(refresh_token_str)
    if not payload:
        return None
    jti = payload.get("jti")
    fam_token = payload.get("fam")
    sub = payload.get("sub")
    if not jti or not fam_token or not sub:
        return None
    try:
        user_id = int(sub)
    except (TypeError, ValueError):
        return None

    row = _get_row_by_jti(db, str(jti))
    if row is None:
        return None

    if row["user_id"] != user_id:
        return None

    if str(fam_token) != str(row["family_id"]):
        return None

    if row["revoked_at"] is not None:
        _revoke_family(db, row["family_id"])
        db.commit()
        return None

    exp_dt = _parse_expiry(row["expires_at"])
    if datetime.utcnow() > exp_dt:
        _revoke_single(db, str(jti))
        db.commit()
        return None

    _revoke_single(db, str(jti))

    new_jti = str(uuid.uuid4())
    delta = timedelta(days=int(settings.REFRESH_TOKEN_EXPIRE_DAYS))
    exp_dt = datetime.utcnow() + delta
    new_expire_ts = int(exp_dt.timestamp())

    ua = (user_agent or "")[:500] or None
    db.execute(
        text(
            """
            INSERT INTO refresh_tokens (jti, user_id, family_id, expires_at, user_agent)
            VALUES (:jti, :uid, :fam, :exp, :ua)
            """
        ),
        {
            "jti": new_jti,
            "uid": user_id,
            "fam": row["family_id"],
            "exp": _dt_str(exp_dt),
            "ua": ua,
        },
    )
    db.commit()

    new_refresh = create_refresh_token(user_id, new_jti, row["family_id"], expire_ts=new_expire_ts)

    repo = UserRepository()
    user = repo.get_by_id(db, user_id)
    if not user or user.status != "active":
        return None

    is_pa = int(getattr(user, "is_platform_admin", 0) or 0) == 1
    if not is_pa and user.company_id:
        from models.company import Company

        comp = db.query(Company).filter(Company.id == user.company_id).first()
        if comp and int(getattr(comp, "is_active", 1) or 0) != 1:
            return None

    result = build_result(db, user)
    result["refresh_token"] = new_refresh
    return result
