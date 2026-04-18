"""إنشاء محركات SQLAlchemy مع إعدادات مناسبة لـ SQLite و PostgreSQL."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


def create_db_engine(url: str, **extra: Any) -> Engine:
    opts: Dict[str, Any] = dict(extra)
    if url.startswith("postgresql"):
        opts.setdefault("pool_pre_ping", True)
        opts.setdefault("pool_size", 5)
        opts.setdefault("max_overflow", 10)
        return create_engine(url, **opts)
    if url.startswith("sqlite"):
        opts.setdefault("connect_args", {"check_same_thread": False})
        return create_engine(url, **opts)
    return create_engine(url, **opts)
