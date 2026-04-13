from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps import get_db, require_roles
from models.audit import AuditLog
from models.cheque import Cheque
from models.user import User

router = APIRouter()


@router.get("/cheques")
async def get_cheques_report(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "manager")),
):
    query = db.query(Cheque)
    if from_date:
        query = query.filter(Cheque.issue_date >= datetime.strptime(from_date, "%Y-%m-%d"))
    if to_date:
        end = datetime.strptime(to_date, "%Y-%m-%d") + timedelta(days=1)
        query = query.filter(Cheque.issue_date < end)

    cheques = query.all()
    return {
        "summary": {
            "total_count": len(cheques),
            "total_amount": float(sum(c.amount for c in cheques)),
        },
        "details": [
            {
                "cheque_number": c.cheque_number,
                "amount": c.amount,
                "status": c.status,
                "issue_date": c.issue_date.date().isoformat() if c.issue_date else "",
            }
            for c in cheques
        ],
    }


@router.get("/audit")
async def get_audit_log(
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "manager")),
):
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit).all()
    total = db.query(AuditLog).count()
    return {
        "total": total,
        "logs": [
            {
                "id": l.id,
                "action": l.action,
                "details": l.details,
                "user_name": l.user_name,
                "user_role": l.user_role,
                "ip": l.ip,
                "created_at": l.timestamp.isoformat() if l.timestamp else None,
            }
            for l in logs
        ],
    }
