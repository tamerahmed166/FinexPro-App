from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from api.deps import get_db, require_roles
from models.audit import AuditLog
from models.user import User
from services.audit import serialize_audit_log_row

router = APIRouter()


@router.get("/audit-logs")
def list_audit_logs(
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    entity: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    q = db.query(AuditLog).filter(
        or_(
            AuditLog.company_id == current_user.company_id,
            AuditLog.company_id.is_(None),
        )
    )
    if entity:
        q = q.filter(AuditLog.entity == entity.strip())
    total = q.count()
    rows = (
        q.order_by(func.coalesce(AuditLog.created_at, AuditLog.timestamp).desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return {"total": total, "logs": [serialize_audit_log_row(r) for r in rows]}
