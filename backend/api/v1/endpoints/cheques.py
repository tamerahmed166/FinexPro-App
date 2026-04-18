from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from api.deps import get_current_user, get_db, require_roles
from models.audit import AuditLog
from models.bank import Bank
from models.cheque import Cheque, ChequeBook
from models.supplier import Supplier
from models.user import User
from services.audit import log_action
from services.cheque_service import ChequeService

router = APIRouter()
_cheque_service = ChequeService()


def _parse_status_date(raw: Optional[str]) -> Optional[datetime]:
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=422, detail="صيغة تاريخ الحالة يجب أن تكون YYYY-MM-DD")


@router.get("")
async def get_cheques(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    cheques = db.query(Cheque).filter(Cheque.company_id == current_user.company_id).all()
    cheque_ids = [c.id for c in cheques if c.id is not None]
    status_meta = {}
    if cheque_ids:
        logs = (
            db.query(AuditLog)
            .filter(
                AuditLog.entity == "cheque",
                AuditLog.action == "status_update",
                AuditLog.entity_id.in_(cheque_ids),
            )
            .order_by(AuditLog.id.desc())
            .all()
        )
        for lg in logs:
            if lg.entity_id in status_meta:
                continue
            data = lg.new_data if isinstance(lg.new_data, dict) else {}
            st = (data.get("status") or "").strip()
            if st not in ("Cleared", "Returned"):
                continue
            status_meta[lg.entity_id] = {
                "recipient_name": data.get("recipient_name"),
                "status_date": data.get("status_date"),
            }
    return [
        {
            "id": c.id,
            "cheque_number": c.cheque_number,
            "amount": c.amount,
            "status": c.status,
            "issue_date": c.issue_date.date().isoformat() if c.issue_date else None,
            "supplier_id": c.supplier_id,
            "bank_id": c.bank_id,
            "recipient_name": (status_meta.get(c.id) or {}).get("recipient_name"),
            "status_date": (status_meta.get(c.id) or {}).get("status_date"),
        }
        for c in cheques
    ]


@router.post("")
async def create_cheque(
    request: Request,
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
    )
    log_action(
        db,
        user=current_user,
        action="create",
        entity="cheque",
        entity_id=cheque.id,
        new_data={
            "cheque_number": cheque.cheque_number,
            "amount": float(amount),
            "bank_id": bank_id,
            "supplier_id": supplier_id,
            "issue_date": issue_date,
        },
        request=request,
    )
    return {"id": cheque.id, "cheque_number": cheque.cheque_number, "message": "تم إصدار الشيك"}


@router.put("/{cheque_id}")
async def update_cheque(
    request: Request,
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

    old_data = {
        "bank_id": cheque.bank_id,
        "supplier_id": cheque.supplier_id,
        "amount": float(cheque.amount or 0),
        "issue_date": cheque.issue_date.date().isoformat() if cheque.issue_date else None,
        "status": cheque.status,
        "cheque_number": cheque.cheque_number,
    }
    cheque.bank_id = bank_id
    cheque.supplier_id = supplier_id
    cheque.amount = amount
    cheque.issue_date = datetime.strptime(issue_date, "%Y-%m-%d")
    cheque.status = status
    if cheque_number:
        cheque.cheque_number = cheque_number
    db.commit()
    log_action(
        db,
        user=current_user,
        action="update",
        entity="cheque",
        entity_id=cheque_id,
        old_data=old_data,
        new_data={
            "bank_id": bank_id,
            "supplier_id": supplier_id,
            "amount": amount,
            "issue_date": issue_date,
            "status": status,
            "cheque_number": cheque.cheque_number,
        },
        request=request,
    )
    return {"message": "تم تحديث الشيك"}


@router.patch("/{cheque_id}/status")
async def update_cheque_status(
    request: Request,
    cheque_id: int,
    status: str,
    recipient_name: Optional[str] = None,
    status_date: Optional[str] = None,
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

    normalized_status = (status or "").strip()
    allowed_statuses = {"Issued", "Printed", "Cleared", "Cancelled", "Returned", "Draft"}
    if normalized_status not in allowed_statuses:
        raise HTTPException(status_code=400, detail="حالة الشيك غير مدعومة")

    parsed_status_date = _parse_status_date(status_date)
    cleaned_recipient = (recipient_name or "").strip() or None
    if normalized_status not in ("Cleared", "Returned"):
        cleaned_recipient = None
        parsed_status_date = None

    old_data = {
        "status": cheque.status,
    }
    cheque.status = normalized_status
    db.commit()

    log_action(
        db,
        user=current_user,
        action="status_update",
        entity="cheque",
        entity_id=cheque_id,
        old_data=old_data,
        new_data={
            "status": normalized_status,
            "recipient_name": cleaned_recipient,
            "status_date": parsed_status_date.date().isoformat() if parsed_status_date else None,
        },
        request=request,
    )
    return {
        "message": "تم تحديث حالة الشيك",
        "status": normalized_status,
        "recipient_name": cleaned_recipient,
        "status_date": parsed_status_date.date().isoformat() if parsed_status_date else None,
    }


@router.delete("/{cheque_id}")
async def delete_cheque(
    request: Request,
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
    old_data = {
        "cheque_number": cheque.cheque_number,
        "amount": float(cheque.amount or 0),
        "bank_id": cheque.bank_id,
        "supplier_id": cheque.supplier_id,
        "status": cheque.status,
    }
    db.delete(cheque)
    db.commit()
    log_action(
        db,
        user=current_user,
        action="delete",
        entity="cheque",
        entity_id=cheque_id,
        old_data=old_data,
        request=request,
    )
    return {"message": "تم حذف الشيك"}


@router.get("/{cheque_id}/pdf")
async def get_cheque_pdf(
    request: Request,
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
    log_action(
        db,
        user=current_user,
        action="print",
        entity="cheque",
        entity_id=cheque.id,
        new_data={
            "amount": float(cheque.amount or 0),
            "supplier_id": cheque.supplier_id,
            "bank_id": cheque.bank_id,
            "cheque_number": cheque.cheque_number,
        },
        request=request,
    )
    return {"message": "PDF generation endpoint", "cheque_id": cheque_id}
