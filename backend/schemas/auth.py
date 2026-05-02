import re
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class RefreshRequest(BaseModel):
    """اختياري في الجسم للاختبارات؛ المتصفح يعتمد كوكي HttpOnly."""
    refresh_token: Optional[str] = None


class RegisterRequest(BaseModel):
    company_name: str
    username: str
    password: str
    email: str = Field(..., min_length=1, max_length=255)
    full_name: Optional[str] = None
    tax_number: Optional[str] = None
    tax_id: Optional[str] = None

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        s = (v or "").strip()
        if not s:
            raise ValueError("البريد الإلكتروني مطلوب")
        # صيغة بسيطة لعنوان بريدي صالح (لا فراغات؛ نطاق فيه نقطة بعد @)
        if not re.fullmatch(r"^[^@\s]+@[^@\s]+\.[^\s@]{2,}$", s):
            raise ValueError("صيغة البريد الإلكتروني غير صالحة")
        return s
