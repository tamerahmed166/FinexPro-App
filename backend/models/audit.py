from sqlalchemy import Column, DateTime, Integer, JSON, String, Text
from sqlalchemy.sql import func

from database.base import Base


class AuditLog(Base):
    """
    سجل تدقيق لكل مستأجر (قاعدة شركة). لا يُحذف من واجهات API — إلحاق فقط.
    """

    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, nullable=False, index=True)
    company_id = Column(Integer, nullable=True, index=True)

    action = Column(String(100), nullable=False)
    entity = Column(String(100), nullable=False, default="event")
    entity_id = Column(Integer, nullable=True, index=True)

    old_data = Column(JSON, nullable=True)
    new_data = Column(JSON, nullable=True)

    ip_address = Column(String(64), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # أعمدة قديمة للتوافق مع قواعد SQLite الموجودة
    details = Column(Text, nullable=True)
    user_name = Column(String(100), nullable=True)
    user_role = Column(String(50), nullable=True)
    ip = Column(String(50), nullable=True)
    timestamp = Column(DateTime, nullable=True)
