"""أكواد الشركات — فريدة على مستوى المنصة لربط تسجيل الدخول بالمؤسسة الصحيحة."""

from __future__ import annotations

import secrets
import string
from typing import Optional

from sqlalchemy.orm import Session

from models.company import Company

_CODE_ALPHABET = string.ascii_uppercase + string.digits
_CODE_LEN = 6


def normalize_company_code(raw: str | None) -> str:
    if raw is None:
        return ""
    return (raw or "").strip().upper()


def generate_unique_company_code(db: Session) -> str:
    """يولّد رمزاً قصيراً غير مكرر (مثل AB12XY)."""
    for _ in range(80):
        code = "".join(secrets.choice(_CODE_ALPHABET) for _ in range(_CODE_LEN))
        exists = db.query(Company.id).filter(Company.company_code == code).first()
        if not exists:
            return code
    raise RuntimeError("تعذّر توليد company_code فريد")


def find_company_by_code(db: Session, code: str | None) -> Optional[Company]:
    norm = normalize_company_code(code)
    if not norm:
        return None
    return db.query(Company).filter(Company.company_code == norm).first()
