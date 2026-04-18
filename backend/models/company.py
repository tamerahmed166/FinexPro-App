from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from database.base import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    # رمز قصير فريد على مستوى المنصة — يُدخل عند تسجيل الدخول مع اسم المستخدم
    company_code = Column(String(32), unique=True, nullable=True, index=True)
    tax_number = Column(String(50), unique=True, nullable=False)
    currency = Column(String(3), default="EGP")
    db_file_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Integer, default=1)
