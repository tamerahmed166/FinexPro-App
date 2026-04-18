from collections import Counter
from datetime import datetime, timedelta
from typing import Any, Dict, Optional, Tuple

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from api.deps import get_db, require_roles
from models.audit import AuditLog
from models.bank import Bank
from models.cheque import Cheque
from models.supplier import Supplier
from models.user import User
from services.audit import serialize_audit_log_row

router = APIRouter()


def _parse_range(
    from_date: Optional[str], to_date: Optional[str]
) -> Tuple[Optional[datetime], Optional[datetime]]:
    start = None
    end = None
    if from_date:
        start = datetime.strptime(from_date, "%Y-%m-%d")
    if to_date:
        end = datetime.strptime(to_date, "%Y-%m-%d") + timedelta(days=1)
    return start, end


def _apply_cheque_date_filter(query, from_date: Optional[str], to_date: Optional[str]):
    start, end = _parse_range(from_date, to_date)
    if start is not None:
        query = query.filter(Cheque.issue_date >= start)
    if end is not None:
        query = query.filter(Cheque.issue_date < end)
    return query


@router.get("/summary")
async def get_reports_summary(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "manager")),
) -> Dict[str, Any]:
    """مؤشرات الفترة: إجمالي المبالغ، العدد، معدل التحصيل، تنبيهات تكرار أرقام الشيكات."""
    q = _apply_cheque_date_filter(db.query(Cheque), from_date, to_date)
    cheques = q.all()

    def _st(s: Optional[str]) -> str:
        return (s or "").strip()

    total_count = len(cheques)
    total_amount = float(sum(c.amount for c in cheques))
    cleared_amount = float(sum(c.amount for c in cheques if _st(c.status) == "Cleared"))
    pending_amount = float(
        sum(c.amount for c in cheques if _st(c.status) in ("Issued", "Printed"))
    )

    collection_rate = (cleared_amount / total_amount * 100.0) if total_amount > 0 else 0.0

    nums = [c.cheque_number for c in cheques]
    cnt = Counter(nums)
    duplicate_cheque_entries = sum(cnt[n] - 1 for n in cnt if cnt[n] > 1)

    return {
        "total_amount": total_amount,
        "total_count": total_count,
        "cleared_amount": cleared_amount,
        "pending_amount": pending_amount,
        "collection_rate": round(collection_rate, 2),
        "duplicate_cheque_entries": duplicate_cheque_entries,
    }


@router.get("/cheques")
async def get_cheques_report(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "manager")),
):
    total = _apply_cheque_date_filter(db.query(Cheque), from_date, to_date).count()

    base = (
        db.query(Cheque, Bank.name.label("bank_name"), Supplier.name.label("supplier_name"))
        .join(Bank, Cheque.bank_id == Bank.id)
        .join(Supplier, Cheque.supplier_id == Supplier.id)
    )
    base = _apply_cheque_date_filter(base, from_date, to_date)
    rows = (
        base.order_by(Cheque.issue_date.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    cheques_all = _apply_cheque_date_filter(db.query(Cheque), from_date, to_date).all()
    return {
        "summary": {
            "total_count": len(cheques_all),
            "total_amount": float(sum(c.amount for c in cheques_all)),
        },
        "page": page,
        "page_size": page_size,
        "total": total,
        "details": [
            {
                "id": c.id,
                "cheque_number": c.cheque_number,
                "amount": c.amount,
                "status": c.status,
                "issue_date": c.issue_date.date().isoformat() if c.issue_date else "",
                "bank_name": bank_name,
                "payee_name": supplier_name,
            }
            for c, bank_name, supplier_name in rows
        ],
    }


@router.get("/by-bank")
async def report_by_bank(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "manager")),
):
    q = (
        db.query(Bank.name, func.count(Cheque.id), func.coalesce(func.sum(Cheque.amount), 0.0))
        .join(Cheque, Bank.id == Cheque.bank_id)
    )
    q = _apply_cheque_date_filter(q, from_date, to_date)
    rows = q.group_by(Bank.id, Bank.name).order_by(func.sum(Cheque.amount).desc()).all()
    return {
        "rows": [
            {"bank_name": name, "cheque_count": int(cnt), "total_amount": float(amt or 0)}
            for name, cnt, amt in rows
        ]
    }


@router.get("/by-supplier")
async def report_by_supplier(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "manager")),
):
    q = (
        db.query(Supplier.name, func.count(Cheque.id), func.coalesce(func.sum(Cheque.amount), 0.0))
        .join(Cheque, Supplier.id == Cheque.supplier_id)
    )
    q = _apply_cheque_date_filter(q, from_date, to_date)
    rows = (
        q.group_by(Supplier.id, Supplier.name)
        .order_by(func.sum(Cheque.amount).desc())
        .limit(limit)
        .all()
    )
    return {
        "rows": [
            {"supplier_name": name, "cheque_count": int(cnt), "total_amount": float(amt or 0)}
            for name, cnt, amt in rows
        ]
    }


@router.get("/audit")
async def get_audit_log(
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    q = db.query(AuditLog).filter(
        or_(
            AuditLog.company_id == current_user.company_id,
            AuditLog.company_id.is_(None),
        )
    )
    total = q.count()
    logs = (
        q.order_by(func.coalesce(AuditLog.created_at, AuditLog.timestamp).desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return {
        "total": total,
        "logs": [serialize_audit_log_row(l) for l in logs],
    }
