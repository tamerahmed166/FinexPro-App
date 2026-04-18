from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String

from database.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    # التفرد يكون ضمن الشركة (company_id + username) — انظر الترحيل والفهارس الجزئية
    username = Column(String(50), nullable=False, index=True)
    # اسم العمود في SQLite القديمة والعديد من المخططات: hashed_password
    password_hash = Column("hashed_password", String(255), nullable=False)
    full_name = Column(String(200), nullable=False)
    email = Column(String(100), nullable=True)
    role = Column(String(50), default="viewer")
    role_id = Column(Integer, nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)
    status = Column(String(20), default="active")
    is_active = Column(Integer, default=1)
    last_login_at = Column(DateTime, nullable=True)
    pref_theme = Column(String(20), default="dark")
    pref_locale = Column(String(5), default="ar")
    is_platform_admin = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
