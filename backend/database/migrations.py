"""
ترحيلات خفيفة لـ SQLite: إضافة أعمدة ناقصة عند تطور النماذج دون حذف البيانات.
"""

from typing import Dict, List, Tuple

from sqlalchemy import text
from sqlalchemy.engine import Engine

_ALLOWED_TABLES = frozenset(
    {
        "users",
        "companies",
        "banks",
        "suppliers",
        "cheque_books",
        "cheques",
        "invoices",
        "payments",
        "audit_logs",
        "bank_cash_flows",
    }
)


def _sqlite_table_columns(conn, table: str) -> set:
    if table not in _ALLOWED_TABLES:
        raise ValueError("unsupported table")
    rows = conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
    return {row[1] for row in rows}


def _table_exists(conn, table: str) -> bool:
    r = conn.execute(
        text("SELECT 1 FROM sqlite_master WHERE type='table' AND name=:n LIMIT 1"),
        {"n": table},
    ).fetchone()
    return r is not None


def _add_missing_columns(
    conn,
    table: str,
    additions: List[Tuple[str, str]],
    defaults_sql: Dict[str, str],
) -> None:
    if not _table_exists(conn, table):
        return
    for col, typ in additions:
        existing = _sqlite_table_columns(conn, table)
        if col in existing:
            continue
        dflt = defaults_sql.get(col)
        if dflt is not None:
            stmt = f"ALTER TABLE {table} ADD COLUMN {col} {typ} DEFAULT {dflt}"
        else:
            stmt = f"ALTER TABLE {table} ADD COLUMN {col} {typ}"
        conn.execute(text(stmt))


def _migrate_users(conn) -> None:
    if not _table_exists(conn, "users"):
        return

    user_additions: List[Tuple[str, str]] = [
        ("full_name", "VARCHAR(200)"),
        ("email", "VARCHAR(100)"),
        ("role", "VARCHAR(50)"),
        ("role_id", "INTEGER"),
        ("company_id", "INTEGER"),
        ("status", "VARCHAR(20)"),
        ("is_active", "INTEGER"),
        ("last_login_at", "DATETIME"),
        ("pref_theme", "VARCHAR(20)"),
        ("pref_locale", "VARCHAR(5)"),
        ("is_platform_admin", "INTEGER"),
        ("created_at", "DATETIME"),
    ]

    existing = _sqlite_table_columns(conn, "users")

    # كلمة المرور: العمود الفعلي hashed_password (قد يوجد أيضاً password_hash من ترحيل سابق)
    if "hashed_password" not in existing:
        if "password_hash" in existing:
            conn.execute(text("ALTER TABLE users ADD COLUMN hashed_password VARCHAR(255)"))
            conn.execute(text("UPDATE users SET hashed_password = password_hash WHERE password_hash IS NOT NULL"))
        elif "password" in existing:
            conn.execute(text("ALTER TABLE users ADD COLUMN hashed_password VARCHAR(255)"))
            conn.execute(text("UPDATE users SET hashed_password = password WHERE password IS NOT NULL"))
        else:
            conn.execute(text("ALTER TABLE users ADD COLUMN hashed_password VARCHAR(255) NOT NULL DEFAULT ''"))
    elif "password_hash" in existing:
        conn.execute(
            text(
                "UPDATE users SET hashed_password = password_hash "
                "WHERE (hashed_password IS NULL OR hashed_password = '') AND password_hash IS NOT NULL"
            )
        )

    defaults_sql = {
        "full_name": "''",
        "role": "'viewer'",
        "status": "'active'",
        "is_active": "1",
        "pref_theme": "'dark'",
        "pref_locale": "'ar'",
        "is_platform_admin": "0",
        "company_id": "1",
    }

    for col, typ in user_additions:
        existing = _sqlite_table_columns(conn, "users")
        if col in existing:
            continue
        dflt = defaults_sql.get(col)
        if dflt is not None:
            stmt = f"ALTER TABLE users ADD COLUMN {col} {typ} DEFAULT {dflt}"
        else:
            stmt = f"ALTER TABLE users ADD COLUMN {col} {typ}"
        conn.execute(text(stmt))

    if "full_name" in _sqlite_table_columns(conn, "users"):
        conn.execute(text("UPDATE users SET full_name = username WHERE full_name IS NULL OR full_name = ''"))
    if "company_id" in _sqlite_table_columns(conn, "users"):
        conn.execute(
            text(
                "UPDATE users SET company_id = 1 WHERE company_id IS NULL "
                "AND (is_platform_admin IS NULL OR is_platform_admin = 0)"
            )
        )


def _migrate_companies(conn) -> None:
    _add_missing_columns(
        conn,
        "companies",
        [
            ("name", "VARCHAR(200)"),
            ("tax_number", "VARCHAR(50)"),
            ("currency", "VARCHAR(3)"),
            ("db_file_path", "VARCHAR(500)"),
            ("created_at", "DATETIME"),
            ("is_active", "INTEGER"),
        ],
        {"currency": "'EGP'", "is_active": "1"},
    )


def _migrate_banks(conn) -> None:
    _add_missing_columns(
        conn,
        "banks",
        [
            ("name", "VARCHAR(200)"),
            ("code", "VARCHAR(50)"),
            ("templates", "TEXT"),
            ("company_id", "INTEGER"),
            ("created_at", "DATETIME"),
        ],
        {"company_id": "1"},
    )


def _migrate_suppliers(conn) -> None:
    _add_missing_columns(
        conn,
        "suppliers",
        [
            ("name", "VARCHAR(200)"),
            ("tax_number", "VARCHAR(50)"),
            ("email", "VARCHAR(100)"),
            ("phone", "VARCHAR(20)"),
            ("address", "TEXT"),
            ("bank_name", "VARCHAR(200)"),
            ("account_number", "VARCHAR(100)"),
            ("opening_balance", "REAL"),
            ("balance", "REAL"),
            ("active", "INTEGER"),
            ("company_id", "INTEGER"),
            ("created_at", "DATETIME"),
        ],
        {"opening_balance": "0", "balance": "0", "active": "1", "company_id": "1"},
    )


def _migrate_cheque_books(conn) -> None:
    _add_missing_columns(
        conn,
        "cheque_books",
        [
            ("book_name", "VARCHAR(100)"),
            ("start_number", "INTEGER"),
            ("end_number", "INTEGER"),
            ("current_number", "INTEGER"),
            ("is_active", "INTEGER"),
            ("bank_id", "INTEGER"),
            ("company_id", "INTEGER"),
            ("created_at", "DATETIME"),
        ],
        {"is_active": "1", "company_id": "1"},
    )


def _migrate_cheques(conn) -> None:
    _add_missing_columns(
        conn,
        "cheques",
        [
            ("cheque_number", "VARCHAR(50)"),
            ("amount", "REAL"),
            ("amount_text_ar", "TEXT"),
            ("amount_text_en", "TEXT"),
            ("issue_date", "DATETIME"),
            ("status", "VARCHAR(20)"),
            ("bank_id", "INTEGER"),
            ("supplier_id", "INTEGER"),
            ("cheque_book_id", "INTEGER"),
            ("company_id", "INTEGER"),
            ("created_at", "DATETIME"),
        ],
        {"status": "'Issued'", "company_id": "1"},
    )


def _migrate_invoices(conn) -> None:
    _add_missing_columns(
        conn,
        "invoices",
        [
            ("invoice_number", "VARCHAR(50)"),
            ("invoice_date", "DATETIME"),
            ("amount_due", "REAL"),
            ("amount_paid", "REAL"),
            ("status", "VARCHAR(20)"),
            ("supplier_id", "INTEGER"),
            ("cheque_id", "INTEGER"),
            ("created_at", "DATETIME"),
        ],
        {"amount_paid": "0", "status": "'UNPAID'"},
    )


def _migrate_payments(conn) -> None:
    _add_missing_columns(
        conn,
        "payments",
        [
            ("amount", "REAL"),
            ("payment_date", "DATETIME"),
            ("method", "VARCHAR(50)"),
            ("reference", "VARCHAR(100)"),
            ("supplier_id", "INTEGER"),
            ("invoice_id", "INTEGER"),
            ("created_at", "DATETIME"),
        ],
        {"method": "'cash'"},
    )


def _migrate_bank_cash_flows(conn) -> None:
    if _table_exists(conn, "bank_cash_flows"):
        return
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS bank_cash_flows (
                id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
                bank_id INTEGER NOT NULL,
                company_id INTEGER NOT NULL,
                flow_date DATETIME NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                created_at DATETIME,
                FOREIGN KEY (bank_id) REFERENCES banks (id)
            )
            """
        )
    )


def _migrate_audit_logs(conn) -> None:
    _add_missing_columns(
        conn,
        "audit_logs",
        [
            ("action", "VARCHAR(100)"),
            ("details", "TEXT"),
            ("user_id", "INTEGER"),
            ("user_name", "VARCHAR(100)"),
            ("user_role", "VARCHAR(50)"),
            ("ip", "VARCHAR(50)"),
            ("timestamp", "DATETIME"),
            ("company_id", "INTEGER"),
            ("entity", "VARCHAR(100)"),
            ("entity_id", "INTEGER"),
            ("old_data", "TEXT"),
            ("new_data", "TEXT"),
            ("ip_address", "VARCHAR(64)"),
            ("created_at", "DATETIME"),
        ],
        {
            "entity": "'legacy'",
        },
    )


def migrate_sqlite_schema(engine: Engine) -> None:
    if not str(engine.url).startswith("sqlite"):
        return

    from database.sqlite_tenant_auth_migration import apply_sqlite_tenant_auth_migrations

    with engine.begin() as conn:
        _migrate_users(conn)
        _migrate_companies(conn)
        _migrate_banks(conn)
        _migrate_suppliers(conn)
        _migrate_cheque_books(conn)
        _migrate_cheques(conn)
        _migrate_invoices(conn)
        _migrate_payments(conn)
        _migrate_bank_cash_flows(conn)
        _migrate_audit_logs(conn)
        apply_sqlite_tenant_auth_migrations(conn)
