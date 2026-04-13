from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text

from database.base import Base


class ChequeBook(Base):
    __tablename__ = "cheque_books"

    id = Column(Integer, primary_key=True, index=True)
    book_name = Column(String(100), nullable=False)
    start_number = Column(Integer, nullable=False)
    end_number = Column(Integer, nullable=False)
    current_number = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    bank_id = Column(Integer, ForeignKey("banks.id"), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Cheque(Base):
    __tablename__ = "cheques"

    id = Column(Integer, primary_key=True, index=True)
    cheque_number = Column(String(50), nullable=False)
    amount = Column(Float, nullable=False)
    amount_text_ar = Column(Text, nullable=True)
    amount_text_en = Column(Text, nullable=True)
    # DateTime: قواعد قديمة قد تخزّن datetime كنص (مثل "2026-02-19 23:12:09.584663")
    issue_date = Column(DateTime, nullable=False)
    status = Column(String(20), default="Issued")
    bank_id = Column(Integer, ForeignKey("banks.id"), nullable=False)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    cheque_book_id = Column(Integer, ForeignKey("cheque_books.id"), nullable=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
