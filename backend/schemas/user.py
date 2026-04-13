from typing import Optional

from pydantic import BaseModel


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    email: Optional[str]
    role: str
    status: Optional[str] = None

    class Config:
        from_attributes = True
