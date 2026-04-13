from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.deps import get_current_user, get_db, require_roles
from models.bank import Bank
from models.cheque import ChequeBook
from models.user import User

router = APIRouter()


@router.get("")
async def get_cheque_books(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    books = db.query(ChequeBook).filter(ChequeBook.company_id == current_user.company_id).all()
    return [
        {
            "id": b.id,
            "book_name": b.book_name,
            "bank_id": b.bank_id,
            "start_number": b.start_number,
            "end_number": b.end_number,
            "current_number": b.current_number,
            "is_active": b.is_active,
        }
        for b in books
    ]


@router.post("")
async def create_cheque_book(
    bank_id: int,
    book_name: str,
    start_number: int,
    end_number: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    bank = db.query(Bank).filter(Bank.id == bank_id, Bank.company_id == current_user.company_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="البنك غير موجود")

    book = ChequeBook(
        company_id=current_user.company_id,
        bank_id=bank_id,
        book_name=book_name,
        start_number=start_number,
        end_number=end_number,
        current_number=start_number,
        is_active=True,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return {"id": book.id, "book_name": book.book_name}


@router.put("/{book_id}")
async def update_cheque_book(
    book_id: int,
    bank_id: int,
    book_name: str,
    start_number: int,
    end_number: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    book = (
        db.query(ChequeBook)
        .filter(ChequeBook.id == book_id, ChequeBook.company_id == current_user.company_id)
        .first()
    )
    if not book:
        raise HTTPException(status_code=404, detail="دفتر الشيكات غير موجود")
    bank = db.query(Bank).filter(Bank.id == bank_id, Bank.company_id == current_user.company_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="البنك غير موجود")
    book.company_id = current_user.company_id
    book.bank_id = bank_id
    book.book_name = book_name
    book.start_number = start_number
    book.end_number = end_number
    db.commit()
    return {"message": "تم تحديث دفتر الشيكات"}
