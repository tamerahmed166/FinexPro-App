from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from api.deps import get_current_user, get_db
from models.cheque import Cheque
from models.supplier import Supplier
from models.user import User

router = APIRouter()


@router.get("/stats")
async def get_stats(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    total = db.query(func.sum(Cheque.amount)).scalar() or 0
    pending = db.query(func.sum(Cheque.amount)).filter(Cheque.status == "Issued").scalar() or 0
    cleared = db.query(func.sum(Cheque.amount)).filter(Cheque.status == "Cleared").scalar() or 0
    supplier_count = db.query(Supplier).count() or 0

    return {
        "total_amount": float(total),
        "pending_amount": float(pending),
        "cleared_amount": float(cleared),
        "supplier_count": supplier_count,
    }


@router.get("/recent-activity")
async def get_recent_activity(limit: int = 10, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    recent = db.query(Cheque).order_by(Cheque.created_at.desc()).limit(limit).all()
    return [
        {
            "id": c.id,
            "description": f"تم إصدار شيك رقم {c.cheque_number} بقيمة {c.amount}",
            "time": c.created_at.isoformat() if c.created_at else None,
            "color": "bg-emerald-500",
        }
        for c in recent
    ]
