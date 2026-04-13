from typing import Optional

from sqlalchemy.orm import Session

from models.cheque import Cheque, ChequeBook


class ChequeRepository:
    def get_book(self, db: Session, book_id: int) -> Optional[ChequeBook]:
        return db.query(ChequeBook).filter(ChequeBook.id == book_id).first()

    def get_cheque(self, db: Session, cheque_id: int) -> Optional[Cheque]:
        return db.query(Cheque).filter(Cheque.id == cheque_id).first()
