import json
from datetime import date, datetime, time
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import func
from sqlalchemy.orm import Session

from api.deps import get_current_user, get_db, require_roles
from services.audit import log_action
from models.bank import Bank
from models.bank_cash_flow import BankCashFlow
from models.cheque import Cheque
from models.supplier import Supplier
from models.user import User
from schemas.bank import BankUpdateBody

router = APIRouter()


def _bank_snapshot(bank: Bank) -> Dict[str, Any]:
    templates: Any = []
    if bank.templates:
        try:
            templates = json.loads(bank.templates)
        except json.JSONDecodeError:
            templates = []
    return {"name": bank.name, "code": bank.code, "templates": templates}


def _d(dt: Any) -> Optional[date]:
    if dt is None:
        return None
    if isinstance(dt, datetime):
        return dt.date()
    if isinstance(dt, date):
        return dt
    return None


def _cheque_status_label_ar(status: Optional[str]) -> str:
    return {
        "Issued": "صادر",
        "Printed": "مطبوع",
        "Cleared": "محصل",
        "Cancelled": "ملغى",
        "Returned": "مرتجع",
        "Draft": "مسودة",
    }.get(status or "", "شيك")


@router.get("")
async def get_banks(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    banks = db.query(Bank).filter(Bank.company_id == current_user.company_id).all()
    result = []
    for bank in banks:
        templates = []
        if bank.templates:
            try:
                templates = json.loads(bank.templates)
            except json.JSONDecodeError:
                templates = []
        result.append(
            {
                "id": bank.id,
                "name": bank.name,
                "code": bank.code,
                "templates": templates,
                "company_id": bank.company_id,
            }
        )
    return result


@router.post("")
async def create_bank(
    request: Request,
    name: str,
    code: Optional[str] = None,
    templates: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    bank = Bank(company_id=current_user.company_id, name=name, code=code, templates=templates)
    db.add(bank)
    db.commit()
    db.refresh(bank)
    log_action(
        db,
        user=current_user,
        action="create",
        entity="bank",
        entity_id=bank.id,
        new_data=_bank_snapshot(bank),
        request=request,
    )
    return {"id": bank.id, "name": bank.name, "code": bank.code}


@router.put("/{bank_id}")
async def update_bank(
    request: Request,
    bank_id: int,
    body: BankUpdateBody,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    bank = db.query(Bank).filter(Bank.id == bank_id, Bank.company_id == current_user.company_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="البنك غير موجود")
    old_data = _bank_snapshot(bank)
    payload = body.model_dump(exclude_unset=True)
    if "name" in payload:
        bank.name = body.name
    if "code" in payload:
        bank.code = body.code
    if "templates" in payload:
        t = payload["templates"]
        bank.templates = json.dumps(t, ensure_ascii=False) if t is not None else None
    db.commit()
    db.refresh(bank)
    log_action(
        db,
        user=current_user,
        action="update",
        entity="bank",
        entity_id=bank_id,
        old_data=old_data,
        new_data=_bank_snapshot(bank),
        request=request,
    )
    return {"message": "تم تحديث البنك"}


@router.delete("/{bank_id}")
async def delete_bank(
    request: Request,
    bank_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    bank = db.query(Bank).filter(Bank.id == bank_id, Bank.company_id == current_user.company_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="البنك غير موجود")
    old_data = _bank_snapshot(bank)
    db.delete(bank)
    db.commit()
    log_action(
        db,
        user=current_user,
        action="delete",
        entity="bank",
        entity_id=bank_id,
        old_data=old_data,
        request=request,
    )
    return {"message": "تم حذف البنك"}


@router.get("/{bank_id}/ledger")
async def get_bank_ledger(
    bank_id: int,
    from_date: Optional[str] = Query(None, description="YYYY-MM-DD"),
    to_date: Optional[str] = Query(None, description="YYYY-MM-DD"),
    kind: str = Query("all", description="all | cheque | cash_flow"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bank = db.query(Bank).filter(Bank.id == bank_id, Bank.company_id == current_user.company_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="البنك غير موجود")

    fd = datetime.strptime(from_date, "%Y-%m-%d").date() if from_date else None
    td = datetime.strptime(to_date, "%Y-%m-%d").date() if to_date else None
    kind = (kind or "all").lower()
    if kind not in ("all", "cheque", "cash_flow"):
        kind = "all"

    raw: List[Dict[str, Any]] = []

    cheques_q = (
        db.query(Cheque, Supplier.name.label("supplier_name"))
        .join(Supplier, Cheque.supplier_id == Supplier.id)
        .filter(Cheque.bank_id == bank_id, Cheque.company_id == current_user.company_id)
        .all()
    )
    for chq, supplier_name in cheques_q:
        raw.append(
            {
                "id": chq.id,
                "kind": "cheque",
                "dt": chq.issue_date,
                "description": f"شيك — المورد: {supplier_name or '—'} — رقم {chq.cheque_number}",
                "cheque_number": chq.cheque_number,
                "debit": 0.0,
                "credit": float(chq.amount or 0),
                "status": chq.status,
                "status_label": _cheque_status_label_ar(chq.status),
                "sort_key": 2,
            }
        )

    flows = (
        db.query(BankCashFlow)
        .filter(BankCashFlow.bank_id == bank_id, BankCashFlow.company_id == current_user.company_id)
        .all()
    )
    for f in flows:
        amt = float(f.amount or 0)
        if amt >= 0:
            debit, credit = amt, 0.0
        else:
            debit, credit = 0.0, abs(amt)
        desc = (f.description or "").strip() or "تدفق نقدي"
        raw.append(
            {
                "id": f.id,
                "kind": "cash_flow",
                "dt": f.flow_date,
                "description": desc,
                "cheque_number": None,
                "debit": debit,
                "credit": credit,
                "status": "manual",
                "status_label": "تدفق نقدي",
                "sort_key": 1,
            }
        )

    raw.sort(key=lambda x: (_d(x["dt"]) or date.min, x["sort_key"], x["id"]))

    opening = 0.0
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
    closing = balance_before
    for x in displayed:
        closing += x["debit"] - x["credit"]
        dd = _d(x["dt"])
        rows_out.append(
            {
                "date": dd.isoformat() if dd else None,
                "description": x["description"],
                "cheque_number": x["cheque_number"],
                "debit": x["debit"],
                "credit": x["credit"],
                "balance": closing,
                "status": x["status"],
                "status_label": x["status_label"],
                "kind": x["kind"],
                "entry_id": x["id"],
            }
        )

    chq_sum = (
        db.query(func.coalesce(func.sum(Cheque.amount), 0))
        .filter(Cheque.bank_id == bank_id, Cheque.company_id == current_user.company_id)
        .scalar()
        or 0
    )
    flow_sum = (
        db.query(func.coalesce(func.sum(BankCashFlow.amount), 0))
        .filter(BankCashFlow.bank_id == bank_id, BankCashFlow.company_id == current_user.company_id)
        .scalar()
        or 0
    )
    txn_count = len(raw)

    return {
        "bank_id": bank_id,
        "bank_name": bank.name,
        "bank_code": bank.code,
        "opening_balance": opening,
        "summary": {
            "total_cheques_out": float(chq_sum),
            "net_cash_flow_total": float(flow_sum),
            "transaction_count": txn_count,
            "remaining_balance": float(closing),
        },
        "rows": rows_out,
        "period_opening_balance": balance_before,
    }


@router.post("/{bank_id}/cash-flows")
async def add_bank_cash_flow(
    bank_id: int,
    flow_date: str,
    amount: float,
    description: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    bank = db.query(Bank).filter(Bank.id == bank_id, Bank.company_id == current_user.company_id).first()
    if not bank:
        raise HTTPException(status_code=404, detail="البنك غير موجود")
    try:
        d = datetime.strptime(flow_date.strip(), "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="تاريخ غير صالح (YYYY-MM-DD)")
    dt = datetime.combine(d, time(12, 0, 0))
    row = BankCashFlow(
        bank_id=bank_id,
        company_id=current_user.company_id,
        flow_date=dt,
        amount=float(amount),
        description=description,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "message": "تم تسجيل التدفق النقدي"}


@router.delete("/{bank_id}/cash-flows/{flow_id}")
async def delete_bank_cash_flow(
    bank_id: int,
    flow_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    row = (
        db.query(BankCashFlow)
        .filter(
            BankCashFlow.id == flow_id,
            BankCashFlow.bank_id == bank_id,
            BankCashFlow.company_id == current_user.company_id,
        )
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="السجل غير موجود")
    db.delete(row)
    db.commit()
    return {"message": "تم حذف التدفق النقدي"}
