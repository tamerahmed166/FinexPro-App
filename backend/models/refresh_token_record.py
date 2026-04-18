"""جدول refresh_tokens في registry (للإنشاء عبر SQLAlchemy على PostgreSQL)."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from database.base import Base


class RefreshTokenRecord(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, autoincrement=True)
    jti = Column(String(128), unique=True, nullable=False, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    family_id = Column(String(64), nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    revoked_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_agent = Column(String(500), nullable=True)
