from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from database.base import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(100), nullable=False)
    details = Column(Text, nullable=True)
    user_id = Column(Integer, nullable=False)
    user_name = Column(String(100), nullable=True)
    user_role = Column(String(50), nullable=True)
    ip = Column(String(50), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
