from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from database.base import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    tax_number = Column(String(50), unique=True, nullable=False)
    currency = Column(String(3), default="EGP")
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Integer, default=1)
