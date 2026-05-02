from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, extract, func
from sqlalchemy.orm import Session

from api.deps import get_current_user, get_db
from models.bank import Bank
from models.bank_cash_flow import BankCashFlow
from models.cheque import Cheque
from models.supplier import Supplier
from models.user import User

router = APIRouter()

MONTH_NAMES_AR = [
    "",
    "يناير",
    "فبراير",
    "مارس",
    "أبريل",
    "مايو",
    "يونيو",
    "يوليو",
    "أغسطس",
    "سبتمبر",
    "أكتوبر",
    "نوفمبر",
    "ديسمبر",
]


def _status_ar(status: Optional[str]) -> str:
    return {
        "Issued": "صادر",
        "Printed": "مطبوع",
        "Cleared": "محصل",
        "Cancelled": "ملغى",
        "Returned": "مرتجع",
        "Draft": "مسودة",
    }.get(status or "", status or "—")


def _company_cheques(db: Session, company_id: int):
    return db.query(Cheque).filter(Cheque.company_id == company_id)


def _company_suppliers(db: Session, company_id: int):
    return db.query(Supplier).filter(Supplier.company_id == company_id)


@router.get("/stats")
async def get_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    cid = current_user.company_id
    base = db.query(func.coalesce(func.sum(Cheque.amount), 0)).filter(Cheque.company_id == cid)
    total = base.scalar() or 0
    pending_amt = (
        db.query(func.coalesce(func.sum(Cheque.amount), 0))
        .filter(Cheque.company_id == cid, Cheque.status == "Issued")
        .scalar()
        or 0
    )
    cleared = (
        db.query(func.coalesce(func.sum(Cheque.amount), 0))
        .filter(Cheque.company_id == cid, Cheque.status == "Cleared")
        .scalar()
        or 0
    )
    supplier_count = _company_suppliers(db, cid).count() or 0

    cq = _company_cheques(db, cid)
    pending_statuses = ("Issued", "Printed", "Draft")
    pending_approval_count = int(cq.filter(Cheque.status.in_(pending_statuses)).count() or 0)

    return {
        "total_amount": float(total),
        "pending_amount": float(pending_amt),
        "cleared_amount": float(cleared),
        "supplier_count": supplier_count,
        "pending_approval_count": pending_approval_count,
    }


@router.get("/overview")
async def dashboard_overview(
    year: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """بيانات مجمعة للوحة التحكم: مؤشرات، شهري، بنوك، موردين."""
    cid = current_user.company_id
    y = year or datetime.utcnow().year

    cq = _company_cheques(db, cid)

    total_issued = float(cq.with_entities(func.coalesce(func.sum(Cheque.amount), 0)).scalar() or 0)

    pending_statuses = ("Issued", "Printed", "Draft")
    pending_approval_count = cq.filter(Cheque.status.in_(pending_statuses)).count() or 0

    suppliers = _company_suppliers(db, cid).all()
    supplier_payables = float(sum(max(0.0, float(s.balance or 0)) for s in suppliers))
    today_key = datetime.utcnow().date().isoformat()
    delivered_statuses = ("Issued", "Printed", "Cleared")

    monthly: List[Dict[str, Any]] = []
    for m in range(1, 13):
        amt = (
            cq.filter(
                extract("year", Cheque.issue_date) == y,
                extract("month", Cheque.issue_date) == m,
            )
            .with_entities(func.coalesce(func.sum(Cheque.amount), 0))
            .scalar()
            or 0
        )
        monthly.append(
            {
                "month": m,
                "year": y,
                "label": MONTH_NAMES_AR[m],
                "amount": float(amt),
            }
        )

    # الرصيد الفعلي لكل بنك = مجموع التدفقات النقدية − مجموع الشيكات (نفس منطق دفتر البنك مع رصيد افتتاحي 0)
    banks = db.query(Bank).filter(Bank.company_id == cid).order_by(Bank.id).all()
    bank_distribution: List[Dict[str, Any]] = []
    for bank in banks:
        flow_sum = (
            db.query(func.coalesce(func.sum(BankCashFlow.amount), 0.0))
            .filter(BankCashFlow.bank_id == bank.id, BankCashFlow.company_id == cid)
            .scalar()
            or 0.0
        )
        chq_sum = (
            db.query(func.coalesce(func.sum(Cheque.amount), 0.0))
            .filter(Cheque.bank_id == bank.id, Cheque.company_id == cid)
            .scalar()
            or 0.0
        )
        balance = float(flow_sum) - float(chq_sum)
        code = (bank.code or "").strip()
        label = f"{bank.name}-{code}" if code else bank.name
        bank_distribution.append(
            {
                "bank_id": bank.id,
                "label": label,
                "bank_name": bank.name,
                "code": bank.code,
                "balance": balance,
                "percent": 0.0,
            }
        )
    bank_distribution.sort(key=lambda x: x["balance"], reverse=True)
    bal_list = [float(x["balance"]) for x in bank_distribution]
    bank_total_balance = float(sum(bal_list))
    total_positive = sum(max(0.0, b) for b in bal_list)
    if total_positive > 0:
        for x in bank_distribution:
            b = float(x["balance"])
            x["percent"] = round(100.0 * max(0.0, b) / total_positive, 1)
    else:
        tot_abs = sum(abs(b) for b in bal_list)
        if tot_abs > 0:
            for x in bank_distribution:
                x["percent"] = round(100.0 * abs(float(x["balance"])) / tot_abs, 1)
        else:
            for x in bank_distribution:
                x["percent"] = 0.0

    top_q = (
        db.query(Supplier.name, func.count(Cheque.id), func.coalesce(func.sum(Cheque.amount), 0.0))
        .join(Cheque, Cheque.supplier_id == Supplier.id)
        .filter(Supplier.company_id == cid, Cheque.company_id == cid)
        .group_by(Supplier.id, Supplier.name)
        .order_by(desc(func.sum(Cheque.amount)))
        .limit(8)
        .all()
    )
    top_suppliers = [
        {
            "supplier_name": name,
            "cheque_count": int(cnt),
            "total_amount": float(tot or 0),
        }
        for name, cnt, tot in top_q
    ]

    delivered_today_q = cq.filter(
        func.date(Cheque.issue_date) == today_key,
        Cheque.status.in_(delivered_statuses),
    )
    delivered_today_count = int(delivered_today_q.count() or 0)
    delivered_today_amount = float(
        delivered_today_q.with_entities(func.coalesce(func.sum(Cheque.amount), 0)).scalar() or 0
    )

    return {
        "year": y,
        "kpis": {
            "total_issued_amount": total_issued,
            "bank_total_balance": bank_total_balance,
            "pending_approval_count": int(pending_approval_count),
            "supplier_payables": supplier_payables,
            "delivered_today_count": delivered_today_count,
            "delivered_today_amount": delivered_today_amount,
        },
        "monthly_payments": monthly,
        "bank_distribution": bank_distribution,
        "top_suppliers": top_suppliers,
    }


@router.get("/recent-cheques")
async def recent_cheques(
    limit: int = Query(15, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cid = current_user.company_id
    rows = (
        db.query(Cheque, Bank.name, Supplier.name)
        .join(Bank, Cheque.bank_id == Bank.id)
        .join(Supplier, Cheque.supplier_id == Supplier.id)
        .filter(Cheque.company_id == cid, Bank.company_id == cid, Supplier.company_id == cid)
        .order_by(Cheque.issue_date.desc())
        .limit(limit)
        .all()
    )
    out: List[Dict[str, Any]] = []
    for chq, bank_name, supplier_name in rows:
        issue = chq.issue_date
        out.append(
            {
                "id": chq.id,
                "cheque_number": chq.cheque_number,
                "amount": float(chq.amount or 0),
                "status": chq.status,
                "status_label": _status_ar(chq.status),
                "bank_name": bank_name,
                "supplier_name": supplier_name,
                "issue_date": issue.isoformat() if issue else None,
            }
        )
    return out


@router.get("/recent-activity")
async def get_recent_activity(limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    cid = current_user.company_id
    recent = (
        db.query(Cheque)
        .filter(Cheque.company_id == cid)
        .order_by(Cheque.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": c.id,
            "description": f"تم إصدار شيك رقم {c.cheque_number} بقيمة {c.amount}",
            "time": c.created_at.isoformat() if c.created_at else None,
            "color": "bg-emerald-500",
        }
        for c in recent
    ]
