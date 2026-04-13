from datetime import datetime
from typing import Optional, Tuple

from sqlalchemy.orm import Session

from models.audit import AuditLog
from models.cheque import Cheque, ChequeBook
from repositories.cheque_repo import ChequeRepository


class ChequeService:
    def __init__(self) -> None:
        self.repo = ChequeRepository()

    def next_cheque_number(
        self, db: Session, cheque_book_id: Optional[int]
    ) -> Tuple[str, Optional[ChequeBook]]:
        if not cheque_book_id:
            return f"CHK{datetime.now().strftime('%Y%m%d%H%M%S')}", None

        book = self.repo.get_book(db, cheque_book_id)
        if book and book.current_number <= book.end_number:
            num = str(book.current_number)
            book.current_number += 1
            db.add(book)
            return num, book
        return f"CHK{datetime.now().strftime('%Y%m%d%H%M%S')}", None

    def create_cheque(
        self,
        db: Session,
        company_id: int,
        bank_id: int,
        supplier_id: int,
        amount: float,
        issue_date_str: str,
        amount_text_ar: Optional[str],
        cheque_book_id: Optional[int],
        user_id: int,
        username: str,
        user_role: str,
    ) -> Cheque:
        cheque_number, _ = self.next_cheque_number(db, cheque_book_id)

        cheque = Cheque(
            company_id=company_id,
            bank_id=bank_id,
            supplier_id=supplier_id,
            amount=amount,
            cheque_number=cheque_number,
            issue_date=datetime.strptime(issue_date_str, "%Y-%m-%d"),
            amount_text_ar=amount_text_ar,
            cheque_book_id=cheque_book_id,
            status="Issued",
        )
        db.add(cheque)
        db.flush()
        db.refresh(cheque)

        audit = AuditLog(
            action="إصدار شيك",
            details=f"تم إصدار شيك رقم {cheque_number} بقيمة {amount}",
            user_id=user_id,
            user_name=username,
            user_role=user_role,
            ip="127.0.0.1",
        )
        db.add(audit)
        db.commit()
        db.refresh(cheque)
        return cheque
