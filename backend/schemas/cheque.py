from typing import Optional

from pydantic import BaseModel


class ChequeOut(BaseModel):
    id: int
    cheque_number: str
    amount: float
    status: str
    issue_date: Optional[str]
    supplier_id: int
    bank_id: int

    class Config:
        from_attributes = True
