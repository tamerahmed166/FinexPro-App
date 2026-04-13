from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.deps import get_current_user, get_db, require_roles
from models.bank import Bank
from models.cheque import Cheque, ChequeBook
from models.supplier import Supplier
from models.user import User
from services.cheque_service import ChequeService

router = APIRouter()
_cheque_service = ChequeService()


@router.get("")
async def get_cheques(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    cheques = db.query(Cheque).filter(Cheque.company_id == current_user.company_id).all()
    return [
        {
            "id": c.id,
            "cheque_number": c.cheque_number,
            "amount": c.amount,
            "status": c.status,
            "issue_date": c.issue_date.date().isoformat() if c.issue_date else None,
            "supplier_id": c.supplier_id,
            "bank_id": c.bank_id,
        }
        for c in cheques
    ]


@router.post("")
async def create_cheque(
    bank_id: int,
    supplier_id: int,
    amount: float,
    issue_date: str,
    amount_text_ar: Optional[str] = None,
    cheque_book_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    bank = db.query(Bank).filter(Bank.id == bank_id, Bank.company_id == current_user.company_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="البنك غير موجود")

    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.company_id == current_user.company_id)
        .first()
    )
    if not supplier:
        raise HTTPException(status_code=404, detail="المورد غير موجود")

    if cheque_book_id is not None:
        book = (
            db.query(ChequeBook)
            .filter(ChequeBook.id == cheque_book_id, ChequeBook.company_id == current_user.company_id)
            .first()
        )
        if not book:
            raise HTTPException(status_code=404, detail="دفتر الشيكات غير موجود")
        if book.bank_id != bank_id:
            raise HTTPException(status_code=400, detail="دفتر الشيكات لا يتبع البنك المحدد")

    cheque = _cheque_service.create_cheque(
        db,
        company_id=current_user.company_id,
        bank_id=bank_id,
        supplier_id=supplier_id,
        amount=amount,
        issue_date_str=issue_date,
        amount_text_ar=amount_text_ar,
        cheque_book_id=cheque_book_id,
        user_id=current_user.id,
        username=current_user.username,
        user_role=current_user.role or "user",
    )
    return {"id": cheque.id, "cheque_number": cheque.cheque_number, "message": "تم إصدار الشيك"}


@router.put("/{cheque_id}")
async def update_cheque(
    cheque_id: int,
    bank_id: int,
    supplier_id: int,
    amount: float,
    issue_date: str,
    status: str,
    cheque_number: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    cheque = (
        db.query(Cheque)
        .filter(Cheque.id == cheque_id, Cheque.company_id == current_user.company_id)
        .first()
    )
    if not cheque:
        raise HTTPException(status_code=404, detail="الشيك غير موجود")

    bank = db.query(Bank).filter(Bank.id == bank_id, Bank.company_id == current_user.company_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="البنك غير موجود")

    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.company_id == current_user.company_id)
        .first()
    )
    if not supplier:
        raise HTTPException(status_code=404, detail="المورد غير موجود")

    cheque.bank_id = bank_id
    cheque.supplier_id = supplier_id
    cheque.amount = amount
    cheque.issue_date = datetime.strptime(issue_date, "%Y-%m-%d")
    cheque.status = status
    if cheque_number:
        cheque.cheque_number = cheque_number
    db.commit()
    return {"message": "تم تحديث الشيك"}


@router.delete("/{cheque_id}")
async def delete_cheque(
    cheque_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    cheque = (
        db.query(Cheque)
        .filter(Cheque.id == cheque_id, Cheque.company_id == current_user.company_id)
        .first()
    )
    if not cheque:
        raise HTTPException(status_code=404, detail="الشيك غير موجود")
    db.delete(cheque)
    db.commit()
    return {"message": "تم حذف الشيك"}


@router.get("/{cheque_id}/pdf")
async def get_cheque_pdf(
    cheque_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cheque = (
        db.query(Cheque)
        .filter(Cheque.id == cheque_id, Cheque.company_id == current_user.company_id)
        .first()
    )
    if not cheque:
        raise HTTPException(status_code=404, detail="الشيك غير موجود")
    return {"message": "PDF generation endpoint", "cheque_id": cheque_id}
