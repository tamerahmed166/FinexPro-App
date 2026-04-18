from typing import Optional

from pydantic import BaseModel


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
    email: Optional[str] = None
    full_name: Optional[str] = None
    tax_number: Optional[str] = None
    tax_id: Optional[str] = None
