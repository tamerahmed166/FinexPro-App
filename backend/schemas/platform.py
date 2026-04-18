from typing import Optional

from pydantic import BaseModel, Field


class BootstrapPlatformAdminRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=2, max_length=200)
    email: Optional[str] = None


class PlatformCompanyCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    tax_number: str = Field(..., min_length=1, max_length=50)
    currency: str = Field(default="EGP", max_length=3)
    admin_username: Optional[str] = None
    admin_password: Optional[str] = None
    admin_full_name: Optional[str] = None


class PlatformCompanyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=200)
    tax_number: Optional[str] = Field(None, max_length=50)
    is_active: Optional[int] = Field(None, ge=0, le=1)


class PlatformUserCreate(BaseModel):
    company_id: int
    username: str = Field(..., min_length=2, max_length=50)
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=2, max_length=200)
    email: Optional[str] = None
    role_id: int = Field(default=1, ge=1, le=3)


class PlatformUserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=2, max_length=50)
    full_name: Optional[str] = Field(None, min_length=2, max_length=200)
    email: Optional[str] = None
    role_id: Optional[int] = Field(None, ge=1, le=3)
    status: Optional[str] = None
    is_active: Optional[int] = Field(None, ge=0, le=1)
