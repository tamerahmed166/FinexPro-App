from typing import Optional

from pydantic import BaseModel, Field


class SupplierCreateBody(BaseModel):
    name: str = Field(..., min_length=1)
    tax_number: str = Field(..., min_length=1)
    email: Optional[str] = None
    phone: Optional[str] = None
    bank_account: Optional[str] = None
    opening_balance: float = 0


class SupplierUpdateBody(BaseModel):
    name: str = Field(..., min_length=1)
    tax_number: str = Field(..., min_length=1)
    email: Optional[str] = None
    phone: Optional[str] = None
    bank_account: Optional[str] = None
    opening_balance: Optional[float] = None
