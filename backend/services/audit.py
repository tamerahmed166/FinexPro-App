"""
كتابة وعرض سجلات التدقيق (tenant-scoped). لا توجد عمليات حذف من الواجهة.
"""

from __future__ import annotations

import json
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session
from starlette.requests import Request

from models.audit import AuditLog
from models.user import User


def client_ip(request: Optional[Request]) -> Optional[str]:
    if not request:
        return None
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip() or None
    if request.client:
        return request.client.host
    return None


def _json_safe(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def log_action(
    db: Session,
    *,
    user: Optional[User],
    action: str,
    entity: str,
    entity_id: Optional[int] = None,
    old_data: Optional[Dict[str, Any]] = None,
    new_data: Optional[Dict[str, Any]] = None,
    request: Optional[Request] = None,
    commit: bool = True,
    details: Optional[str] = None,
    user_id: Optional[int] = None,
    company_id: Optional[int] = None,
) -> AuditLog:
    """
    user أو (user_id + company_id) مطلوبان لربط السجل بالمستأجر.
    """
    uid = user.id if user is not None else user_id
    if uid is None:
        raise ValueError("audit log requires user or user_id")

    cid = getattr(user, "company_id", None) if user is not None else company_id

    ip = client_ip(request)
    log = AuditLog(
        user_id=int(uid),
        company_id=int(cid) if cid is not None else None,
        action=action,
        entity=entity,
        entity_id=entity_id,
        old_data=_json_safe(old_data) if old_data is not None else None,
        new_data=_json_safe(new_data) if new_data is not None else None,
        ip_address=ip,
        details=details,
        user_name=getattr(user, "username", None) if user is not None else None,
        user_role=(getattr(user, "role", None) or None) if user is not None else None,
        ip=ip,
    )
    db.add(log)
    if commit:
        db.commit()
        db.refresh(log)
    else:
        db.flush()
    return log


def _brief_json(data: Optional[Dict[str, Any]], max_len: int = 1200) -> str:
    if not data:
        return ""
    try:
        s = json.dumps(data, ensure_ascii=False)
    except (TypeError, ValueError):
        s = str(data)
    return s if len(s) <= max_len else s[: max_len - 3] + "..."


def serialize_audit_log_row(log: AuditLog) -> Dict[str, Any]:
    """توحيد شكل الاستجابة للواجهة والتقارير (يشمل السجلات القديمة)."""
    created = log.created_at or log.timestamp
    ip = log.ip_address or log.ip
    details = log.details
    if not details:
        parts = []
        if log.entity and log.entity not in ("legacy", "event"):
            parts.append(log.entity)
        if log.entity_id is not None:
            parts.append(f"#{log.entity_id}")
        if log.old_data or log.new_data:
            if log.old_data:
                parts.append(f"قبل: {_brief_json(log.old_data)}")
            if log.new_data:
                parts.append(f"بعد: {_brief_json(log.new_data)}")
        if parts:
            details = " — ".join(parts)

    return {
        "id": log.id,
        "action": log.action,
        "entity": log.entity or "legacy",
        "entity_id": log.entity_id,
        "old_data": log.old_data,
        "new_data": log.new_data,
        "details": details,
        "user_id": log.user_id,
        "user_name": log.user_name,
        "user_role": log.user_role,
        "company_id": log.company_id,
        "ip": ip,
        "created_at": created.isoformat() if created else None,
    }
