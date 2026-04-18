import json
import shutil
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import MetaData, Table, text
from sqlalchemy.orm import Session

from api.deps import require_roles
from core.config import settings
from core.security import hash_password, verify_password
from database.tenant_manager import TENANT_SCHEMA_PREFIX, TenantManager
from models.company import Company
from models.user import User
from registry_db import get_registry_db
from services.audit import log_action

router = APIRouter()
BACKUP_ROOT = Path(__file__).resolve().parents[3] / "data" / "backups"
BACKUP_EXTENSIONS = {".db", ".json"}
PG_RESTORE_ORDER = [
    "companies",
    "banks",
    "suppliers",
    "cheque_books",
    "cheques",
    "bank_cash_flows",
    "invoices",
    "payments",
    "audit_logs",
]


def _reject_platform_admin(current_user: User) -> None:
    if int(getattr(current_user, "is_platform_admin", 0) or 0) == 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="استخدم واجهة إدارة المنصة لإدارة المستخدمين",
        )


def _role_from_id(role_id: int) -> str:
    mapping = {1: "admin", 2: "manager", 3: "viewer"}
    return mapping.get(role_id, "viewer")


def _ensure_company_context(user: User) -> int:
    company_id = int(getattr(user, "company_id", 0) or 0)
    if company_id <= 0:
        raise HTTPException(status_code=400, detail="المستخدم غير مرتبط بشركة")
    return company_id


def _tenant_mode() -> str:
    tenant_url = (getattr(settings, "TENANT_DATABASE_URL", None) or "").strip().lower()
    if tenant_url.startswith("postgresql"):
        return "postgresql"
    return "sqlite"


def _tenant_schema(company_id: int) -> str:
    return f"{TENANT_SCHEMA_PREFIX}{company_id}"


def _backup_dir(company_id: int) -> Path:
    p = BACKUP_ROOT / f"company_{company_id}"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _serialize_backup_value(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        return {"__type__": "datetime", "value": value.isoformat()}
    if isinstance(value, date):
        return {"__type__": "date", "value": value.isoformat()}
    if isinstance(value, Decimal):
        return {"__type__": "decimal", "value": str(value)}
    if isinstance(value, dict):
        return {str(k): _serialize_backup_value(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_serialize_backup_value(v) for v in value]
    if isinstance(value, tuple):
        return [_serialize_backup_value(v) for v in value]
    if isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _deserialize_backup_value(value):
    if isinstance(value, dict):
        marker = value.get("__type__")
        if marker == "datetime":
            return datetime.fromisoformat(value.get("value"))
        if marker == "date":
            return date.fromisoformat(value.get("value"))
        if marker == "decimal":
            return Decimal(value.get("value"))
        return {k: _deserialize_backup_value(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_deserialize_backup_value(v) for v in value]
    return value


def _pg_table_names(company_id: int) -> List[str]:
    schema = _tenant_schema(company_id)
    engine = TenantManager.get_engine(company_id)
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = :schema
                  AND table_type = 'BASE TABLE'
                ORDER BY table_name
                """
            ),
            {"schema": schema},
        ).fetchall()
    return [str(r[0]) for r in rows]


def _create_postgresql_backup(company_id: int, out_path: Path) -> None:
    schema = _tenant_schema(company_id)
    engine = TenantManager.get_engine(company_id)
    tables = _pg_table_names(company_id)
    if not tables:
        raise HTTPException(status_code=404, detail="لم يتم العثور على جداول الشركة في PostgreSQL")

    payload = {
        "mode": "postgresql",
        "company_id": company_id,
        "schema": schema,
        "created_at": datetime.utcnow().isoformat(),
        "table_order": tables,
        "tables": {},
    }
    with engine.connect() as conn:
        for table_name in tables:
            q = text(f'SELECT * FROM "{schema}"."{table_name}"')
            rows = conn.execute(q).mappings().all()
            payload["tables"][table_name] = [
                {k: _serialize_backup_value(v) for k, v in dict(row).items()} for row in rows
            ]

    with out_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)


def _postgres_restore_sequence(all_tables: List[str], payload_order: List[str]) -> List[str]:
    out: List[str] = []
    for t in PG_RESTORE_ORDER:
        if t in all_tables and t not in out:
            out.append(t)
    for t in payload_order:
        if t in all_tables and t not in out:
            out.append(t)
    for t in all_tables:
        if t not in out:
            out.append(t)
    return out


def _restore_postgresql_backup(company_id: int, backup_path: Path) -> None:
    with backup_path.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="صيغة النسخة الاحتياطية غير صالحة")

    if payload.get("mode") != "postgresql":
        raise HTTPException(status_code=400, detail="النسخة الاحتياطية ليست من نوع PostgreSQL")

    payload_company_id = int(payload.get("company_id", 0) or 0)
    if payload_company_id and payload_company_id != company_id:
        raise HTTPException(status_code=400, detail="هذه النسخة تخص شركة أخرى")

    schema = _tenant_schema(company_id)
    if payload.get("schema") and payload.get("schema") != schema:
        raise HTTPException(status_code=400, detail="مخطط النسخة الاحتياطية لا يطابق الشركة الحالية")

    table_map = payload.get("tables")
    if not isinstance(table_map, dict) or not table_map:
        raise HTTPException(status_code=400, detail="لا توجد بيانات جداول داخل النسخة الاحتياطية")

    available_tables = _pg_table_names(company_id)
    restore_tables = [t for t in table_map.keys() if t in available_tables]
    if not restore_tables:
        raise HTTPException(status_code=400, detail="لا توجد جداول متطابقة للاستعادة")

    payload_order = payload.get("table_order") if isinstance(payload.get("table_order"), list) else []
    insert_order = _postgres_restore_sequence(restore_tables, payload_order)

    engine = TenantManager.get_engine(company_id)
    metadata = MetaData()
    with engine.begin() as conn:
        quoted = ", ".join([f'"{schema}"."{t}"' for t in restore_tables])
        conn.execute(text(f"TRUNCATE TABLE {quoted} RESTART IDENTITY CASCADE"))
        for table_name in insert_order:
            rows = table_map.get(table_name) or []
            if not isinstance(rows, list) or not rows:
                continue
            table = Table(table_name, metadata, schema=schema, autoload_with=conn)
            clean_rows = [
                {k: _deserialize_backup_value(v) for k, v in row.items()}
                for row in rows
                if isinstance(row, dict)
            ]
            if clean_rows:
                conn.execute(table.insert(), clean_rows)


def _list_company_backups(company_id: int) -> List[dict]:
    root = _backup_dir(company_id)
    rows = []
    for fp in sorted(root.glob("*"), key=lambda x: x.stat().st_mtime, reverse=True):
        if fp.suffix.lower() not in BACKUP_EXTENSIONS:
            continue
        st = fp.stat()
        rows.append(
            {
                "name": fp.name,
                "type": "postgresql" if fp.suffix.lower() == ".json" else "sqlite",
                "size_bytes": int(st.st_size),
                "created_at": datetime.fromtimestamp(st.st_mtime).isoformat(),
            }
        )
    return rows


@router.get("")
async def get_users(
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin")),
):
    _reject_platform_admin(current_user)
    users = (
        db.query(User)
        .filter(User.company_id == current_user.company_id, User.is_platform_admin == 0)
        .all()
    )
    return [
        {
            "id": u.id,
            "username": u.username,
            "full_name": u.full_name,
            "email": u.email,
            "role": u.role,
            "status": u.status,
        }
        for u in users
    ]


@router.post("")
async def create_user(
    username: str,
    password: str,
    full_name: str,
    email: Optional[str] = None,
    role_id: int = 1,
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin")),
):
    _reject_platform_admin(current_user)
    existing = (
        db.query(User)
        .filter(User.username == username, User.company_id == current_user.company_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="اسم المستخدم موجود بالفعل")

    user = User(
        username=username,
        password_hash=hash_password(password),
        full_name=full_name,
        email=email,
        role=_role_from_id(role_id),
        role_id=role_id,
        company_id=current_user.company_id,
        status="active",
        is_active=1,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "username": user.username}


@router.put("/{user_id}")
async def update_user(
    user_id: int,
    username: str,
    full_name: str,
    role_id: int,
    status: str,
    email: Optional[str] = None,
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin")),
):
    _reject_platform_admin(current_user)
    user = db.query(User).filter(User.id == user_id, User.company_id == current_user.company_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    clash = (
        db.query(User)
        .filter(
            User.company_id == current_user.company_id,
            User.username == username,
            User.id != user_id,
        )
        .first()
    )
    if clash:
        raise HTTPException(status_code=400, detail="اسم المستخدم مستخدم مسبقاً في هذه الشركة")
    user.username = username
    user.full_name = full_name
    user.email = email
    user.role = _role_from_id(role_id)
    user.role_id = role_id
    user.status = status
    db.commit()
    return {"message": "تم تحديث المستخدم"}


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin")),
):
    _reject_platform_admin(current_user)
    user = db.query(User).filter(User.id == user_id, User.company_id == current_user.company_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="لا يمكن حذف المستخدم الحالي")
    db.delete(user)
    db.commit()
    return {"message": "تم حذف المستخدم"}


@router.get("/backup/company")
async def list_company_backups(
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    _reject_platform_admin(current_user)
    company_id = _ensure_company_context(current_user)
    return {"items": _list_company_backups(company_id)}


@router.post("/backup/company/create")
async def create_company_backup(
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin", "manager")),
):
    _reject_platform_admin(current_user)
    company_id = _ensure_company_context(current_user)
    mode = _tenant_mode()
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    backup_name = (
        f"company_{company_id}_{timestamp}.json"
        if mode == "postgresql"
        else f"company_{company_id}_{timestamp}.db"
    )
    out_path = _backup_dir(company_id) / backup_name

    if mode == "postgresql":
        _create_postgresql_backup(company_id, out_path)
    else:
        source_path = TenantManager.get_db_path(company_id)
        if not source_path.exists():
            raise HTTPException(status_code=404, detail="قاعدة بيانات الشركة غير موجودة")
        TenantManager.reset_sqlite_engine(company_id)
        shutil.copy2(source_path, out_path)
        TenantManager.reset_sqlite_engine(company_id)

    tenant_db = TenantManager.get_db_session(company_id)
    try:
        log_action(
            tenant_db,
            user=current_user,
            action="backup_create",
            entity="company_data",
            new_data={"backup_name": backup_name},
            commit=True,
        )
    finally:
        tenant_db.close()

    return {
        "message": "تم إنشاء النسخة الاحتياطية",
        "backup": {
            "name": backup_name,
            "size_bytes": int(out_path.stat().st_size),
            "created_at": datetime.fromtimestamp(out_path.stat().st_mtime).isoformat(),
        },
    }


@router.post("/backup/company/restore")
async def restore_company_backup(
    backup_name: str,
    restore_password: str,
    db: Session = Depends(get_registry_db),
    current_user: User = Depends(require_roles("admin")),
):
    _reject_platform_admin(current_user)
    company_id = _ensure_company_context(current_user)
    mode = _tenant_mode()

    if not verify_password(restore_password, current_user.password_hash):
        raise HTTPException(status_code=403, detail="كلمة مرور التأكيد غير صحيحة")

    backup_path = (_backup_dir(company_id) / backup_name).resolve()
    backup_root = _backup_dir(company_id).resolve()
    if backup_root not in backup_path.parents:
        raise HTTPException(status_code=400, detail="اسم ملف النسخة الاحتياطية غير صالح")
    if not backup_path.exists() or backup_path.suffix.lower() not in BACKUP_EXTENSIONS:
        raise HTTPException(status_code=404, detail="ملف النسخة الاحتياطية غير موجود")

    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="الشركة غير موجودة")

    ext = backup_path.suffix.lower()
    if mode == "postgresql":
        if ext != ".json":
            raise HTTPException(status_code=400, detail="نسخة PostgreSQL يجب أن تكون ملف JSON")
        _restore_postgresql_backup(company_id, backup_path)
    else:
        if ext != ".db":
            raise HTTPException(status_code=400, detail="نسخة SQLite يجب أن تكون ملف DB")
        dest_path = TenantManager.get_db_path(company_id)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        TenantManager.reset_sqlite_engine(company_id)
        shutil.copy2(backup_path, dest_path)
        TenantManager.reset_sqlite_engine(company_id)
        TenantManager.init_tenant_db(company_id)

    tenant_db = TenantManager.get_db_session(company_id)
    try:
        log_action(
            tenant_db,
            user=current_user,
            action="backup_restore",
            entity="company_data",
            new_data={"backup_name": backup_name},
            commit=True,
        )
    finally:
        tenant_db.close()

    return {"message": "تمت استعادة النسخة الاحتياطية بنجاح"}
