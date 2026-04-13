from datetime import date, datetime, time
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from api.deps import get_current_user, get_db, require_roles
from models.cheque import Cheque
from models.invoice import Invoice, Payment
from models.supplier import Supplier
from models.user import User

router = APIRouter()


def _d(dt: Any) -> Optional[date]:
    if dt is None:
        return None
    if isinstance(dt, datetime):
        return dt.date()
    if isinstance(dt, date):
        return dt
    return None


def _payment_method_ar(method: Optional[str]) -> str:
    m = (method or "cash").lower().strip()
    if m == "bank_transfer":
        return "تحويل بنكي"
    return "كاش"


def _normalize_payment_method(method: Optional[str]) -> str:
    if not method:
        return "cash"
    m = method.lower().strip()
    if m in ("bank_transfer", "transfer", "bank", "تحويل", "تحويل بنكي"):
        return "bank_transfer"
    return "cash"


@router.get("")
async def get_suppliers(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    suppliers = db.query(Supplier).filter(Supplier.company_id == current_user.company_id).all()
    out = []
    for s in suppliers:
        t_inv = (
            db.query(func.coalesce(func.sum(Invoice.amount_due), 0)).filter(Invoice.supplier_id == s.id).scalar()
            or 0
        )
        t_pay = (
            db.query(func.coalesce(func.sum(Payment.amount), 0)).filter(Payment.supplier_id == s.id).scalar() or 0
        )
        t_chq = (
            db.query(func.coalesce(func.sum(Cheque.amount), 0)).filter(Cheque.supplier_id == s.id).scalar() or 0
        )
        total_paid = float(t_pay) + float(t_chq)
        out.append(
            {
                "id": s.id,
                "name": s.name,
                "tax_number": s.tax_number,
                "email": s.email,
                "phone": s.phone,
                "balance": float(s.balance or 0),
                "total_invoices": float(t_inv),
                "total_paid": total_paid,
            }
        )
    return out


@router.post("")
async def create_supplier(
    name: str,
    tax_number: str,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    bank_account: Optional[str] = None,
    opening_balance: float = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    supplier = Supplier(
        company_id=current_user.company_id,
        name=name,
        tax_number=tax_number,
        email=email,
        phone=phone,
        account_number=bank_account,
        opening_balance=opening_balance,
        balance=opening_balance,
    )
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    return {"id": supplier.id, "name": supplier.name, "balance": supplier.balance}


@router.put("/{supplier_id}")
async def update_supplier(
    supplier_id: int,
    name: str,
    tax_number: str,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    bank_account: Optional[str] = None,
    opening_balance: Optional[float] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.company_id == current_user.company_id)
        .first()
    )
    if not supplier:
        raise HTTPException(status_code=404, detail="المورد غير موجود")
    supplier.name = name
    supplier.tax_number = tax_number
    supplier.email = email
    supplier.phone = phone
    supplier.account_number = bank_account
    if opening_balance is not None:
        supplier.opening_balance = opening_balance
        supplier.balance = opening_balance
    db.commit()
    return {"message": "تم تحديث المورد"}


def _status_label_ar(kind: str, status: Optional[str]) -> str:
    if kind == "invoice":
        return {"UNPAID": "غير مسدد", "PAID": "مسدد", "PARTIAL": "جزئي"}.get(status or "", "فاتورة")
    if kind == "payment":
        return _payment_method_ar(status)
    if kind == "cheque":
        return {
            "Issued": "صادر",
            "Printed": "مطبوع",
            "Cleared": "محصل",
            "Cancelled": "ملغى",
            "Returned": "مرتجع",
            "Draft": "مسودة",
        }.get(status or "", "شيك")
    return status or "—"


@router.get("/{supplier_id}/ledger")
async def get_supplier_ledger(
    supplier_id: int,
    from_date: Optional[str] = Query(None, description="YYYY-MM-DD"),
    to_date: Optional[str] = Query(None, description="YYYY-MM-DD"),
    kind: str = Query("all", description="all | invoice | payment | cheque"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.company_id == current_user.company_id)
        .first()
    )
    if not supplier:
        raise HTTPException(status_code=404, detail="المورد غير موجود")

    fd = datetime.strptime(from_date, "%Y-%m-%d").date() if from_date else None
    td = datetime.strptime(to_date, "%Y-%m-%d").date() if to_date else None
    kind = (kind or "all").lower()
    if kind not in ("all", "invoice", "payment", "cheque"):
        kind = "all"

    raw: List[Dict[str, Any]] = []

    for inv in db.query(Invoice).filter(Invoice.supplier_id == supplier_id).all():
        dt = inv.invoice_date
        raw.append(
            {
                "id": inv.id,
                "kind": "invoice",
                "dt": dt,
                "description": f"فاتورة {inv.invoice_number}",
                "cheque_number": None,
                "debit": float(inv.amount_due or 0),
                "credit": 0.0,
                "status": inv.status,
                "status_label": _status_label_ar("invoice", inv.status),
                "sort_key": 1,
            }
        )

    for pay in db.query(Payment).filter(Payment.supplier_id == supplier_id).all():
        pay_desc = f"سداد للمورد — {_payment_method_ar(pay.method)}"
        if getattr(pay, "reference", None):
            pay_desc += f" — مرجع: {pay.reference}"
        raw.append(
            {
                "id": pay.id,
                "kind": "payment",
                "dt": pay.payment_date,
                "description": pay_desc,
                "cheque_number": None,
                "debit": 0.0,
                "credit": float(pay.amount or 0),
                "status": pay.method,
                "status_label": _payment_method_ar(pay.method),
                "sort_key": 2,
            }
        )

    for chq in (
        db.query(Cheque)
        .filter(Cheque.supplier_id == supplier_id, Cheque.company_id == current_user.company_id)
        .all()
    ):
        raw.append(
            {
                "id": chq.id,
                "kind": "cheque",
                "dt": chq.issue_date,
                "description": "إصدار شيك",
                "cheque_number": chq.cheque_number,
                "debit": 0.0,
                "credit": float(chq.amount or 0),
                "status": chq.status,
                "status_label": _status_label_ar("cheque", chq.status),
                "sort_key": 3,
            }
        )

    raw.sort(
        key=lambda x: (
            x["dt"] or datetime.min,
            x["sort_key"],
            x["id"],
        )
    )

    opening = float(supplier.opening_balance or 0)
    balance_before = opening
    if fd:
        for x in raw:
            dd = _d(x["dt"])
            if not dd or dd >= fd:
                continue
            balance_before += x["debit"] - x["credit"]

    displayed = []
    for x in raw:
        if kind != "all" and x["kind"] != kind:
            continue
        dd = _d(x["dt"])
        if fd and (not dd or dd < fd):
            continue
        if td and (not dd or dd > td):
            continue
        displayed.append(x)

    rows_out: List[Dict[str, Any]] = []
    running = balance_before
    for x in displayed:
        running += x["debit"] - x["credit"]
        dd = _d(x["dt"])
        rows_out.append(
            {
                "date": dd.isoformat() if dd else None,
                "description": x["description"],
                "cheque_number": x["cheque_number"],
                "debit": x["debit"],
                "credit": x["credit"],
                "balance": running,
                "status": x["status"],
                "status_label": x["status_label"],
                "kind": x["kind"],
            }
        )

    inv_sum = (
        db.query(func.coalesce(func.sum(Invoice.amount_due), 0)).filter(Invoice.supplier_id == supplier_id).scalar()
        or 0
    )
    pay_sum = (
        db.query(func.coalesce(func.sum(Payment.amount), 0)).filter(Payment.supplier_id == supplier_id).scalar() or 0
    )
    chq_sum = (
        db.query(func.coalesce(func.sum(Cheque.amount), 0))
        .filter(Cheque.supplier_id == supplier_id, Cheque.company_id == current_user.company_id)
        .scalar()
        or 0
    )
    txn_count = len(raw)

    return {
        "supplier_id": supplier_id,
        "supplier_name": supplier.name,
        "tax_number": supplier.tax_number,
        "opening_balance": opening,
        "closing_balance": float(supplier.balance or 0),
        "summary": {
            "total_invoices": float(inv_sum),
            "total_paid_payments": float(pay_sum),
            "total_paid_cheques": float(chq_sum),
            "total_paid": float(pay_sum) + float(chq_sum),
            "transaction_count": txn_count,
            "remaining_balance": float(supplier.balance or 0),
        },
        "rows": rows_out,
        "period_opening_balance": balance_before,
    }


@router.get("/{supplier_id}/invoices")
async def get_supplier_invoices(
    supplier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.company_id == current_user.company_id)
        .first()
    )
    if not supplier:
        raise HTTPException(status_code=404, detail="المورد غير موجود")
    invoices = db.query(Invoice).filter(Invoice.supplier_id == supplier_id).all()
    return [
        {"id": i.id, "invoice_number": i.invoice_number, "amount_due": i.amount_due, "status": i.status}
        for i in invoices
    ]


@router.post("/{supplier_id}/invoices")
async def create_invoice(
    supplier_id: int,
    invoice_number: str,
    amount_due: float,
    invoice_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.company_id == current_user.company_id)
        .first()
    )
    if not supplier:
        raise HTTPException(status_code=404, detail="المورد غير موجود")
    invoice = Invoice(
        supplier_id=supplier_id,
        invoice_number=invoice_number,
        amount_due=amount_due,
        invoice_date=datetime.strptime(invoice_date, "%Y-%m-%d")
        if invoice_date
        else datetime.combine(date.today(), time.min),
        status="UNPAID",
    )
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return {"id": invoice.id, "invoice_number": invoice.invoice_number}


@router.get("/{supplier_id}/payments")
async def get_supplier_payments(
    supplier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.company_id == current_user.company_id)
        .first()
    )
    if not supplier:
        raise HTTPException(status_code=404, detail="المورد غير موجود")
    payments = db.query(Payment).filter(Payment.supplier_id == supplier_id).all()
    return [
        {
            "id": p.id,
            "amount": p.amount,
            "method": p.method,
            "payment_date": p.payment_date.isoformat() if p.payment_date else None,
            "reference": p.reference,
        }
        for p in payments
    ]


@router.post("/{supplier_id}/payments")
async def create_supplier_payment(
    supplier_id: int,
    amount: float,
    method: str = "cash",
    payment_date: Optional[str] = None,
    reference: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    """تسجيل سداد للمورد (كاش أو تحويل بنكي)."""
    if amount is None or amount <= 0:
        raise HTTPException(status_code=400, detail="أدخل مبلغاً صالحاً")
    supplier = (
        db.query(Supplier)
        .filter(Supplier.id == supplier_id, Supplier.company_id == current_user.company_id)
        .first()
    )
    if not supplier:
        raise HTTPException(status_code=404, detail="المورد غير موجود")
    method_code = _normalize_payment_method(method)
    if payment_date:
        pd = datetime.strptime(payment_date, "%Y-%m-%d")
    else:
        pd = datetime.combine(date.today(), time.min)
    ref = (reference or "").strip() or None
    if method_code == "bank_transfer" and not ref:
        ref = None
    pay = Payment(
        supplier_id=supplier_id,
        amount=float(amount),
        payment_date=pd,
        method=method_code,
        reference=ref,
    )
    db.add(pay)
    supplier.balance = (supplier.balance or 0) - float(amount)
    db.add(supplier)
    db.commit()
    db.refresh(pay)
    return {"id": pay.id, "amount": pay.amount, "method": pay.method, "message": "تم تسجيل السداد"}
