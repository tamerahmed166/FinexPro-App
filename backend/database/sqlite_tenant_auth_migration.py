"""
ترحيل SQLite: رمز الشركة company_code + التفرد (company_id, username) بدلاً من username عالمياً.
يُستدعى من migrate_sqlite_schema ومن تهيئة registry.db.
"""

from __future__ import annotations

import re
import secrets
import string
from typing import Any

from sqlalchemy import text

_CODE_ALPHABET = string.ascii_uppercase + string.digits
_CODE_LEN = 6


def _table_exists(conn, table: str) -> bool:
    r = conn.execute(
        text("SELECT 1 FROM sqlite_master WHERE type='table' AND name=:n LIMIT 1"),
        {"n": table},
    ).fetchone()
    return r is not None


def _column_names(conn, table: str) -> list[str]:
    rows = conn.execute(text(f"PRAGMA table_info({table})")).fetchall()
    return [row[1] for row in rows]


def _gen_code(conn) -> str:
    for _ in range(100):
        c = "".join(secrets.choice(_CODE_ALPHABET) for _ in range(_CODE_LEN))
        r = conn.execute(
            text("SELECT 1 FROM companies WHERE company_code = :c LIMIT 1"),
            {"c": c},
        ).fetchone()
        if not r:
            return c
    raise RuntimeError("sqlite_tenant_auth: cannot generate company_code")


def _apply_company_codes(conn) -> None:
    if not _table_exists(conn, "companies"):
        return
    cols = _column_names(conn, "companies")
    if "company_code" not in cols:
        conn.execute(text("ALTER TABLE companies ADD COLUMN company_code VARCHAR(32)"))
        cols = _column_names(conn, "companies")

    rows = conn.execute(
        text("SELECT id FROM companies WHERE company_code IS NULL OR TRIM(company_code) = ''")
    ).fetchall()
    for (cid,) in rows:
        code = _gen_code(conn)
        conn.execute(
            text("UPDATE companies SET company_code = :code WHERE id = :id"),
            {"code": code, "id": cid},
        )


def _index_exists(conn, name: str) -> bool:
    r = conn.execute(
        text("SELECT 1 FROM sqlite_master WHERE type='index' AND name=:n LIMIT 1"),
        {"n": name},
    ).fetchone()
    return r is not None


def _strip_username_unique_from_create_table(sql: str) -> str:
    """يحذف UNIQUE من تعريف عمود username في نص CREATE TABLE."""
    out = sql
    out = re.sub(
        r'((?:"username"|username)\s+[A-Z]+\s*(?:\(\s*\d+\s*\))?\s*)UNIQUE(\s+NOT\s+NULL)',
        r"\1\2",
        out,
        flags=re.IGNORECASE,
    )
    out = re.sub(
        r'((?:"username"|username)\s+[A-Z]+\s*(?:\(\s*\d+\s*\))?\s*)NOT\s+NULL\s+UNIQUE',
        r"\1NOT NULL",
        out,
        flags=re.IGNORECASE,
    )
    out = re.sub(
        r'((?:"username"|username)\s+[A-Z]+\s*(?:\(\s*\d+\s*\))?\s*)UNIQUE\b',
        r"\1",
        out,
        flags=re.IGNORECASE,
    )
    return out


def _rebuild_users_without_global_username_unique(conn) -> None:
    if not _table_exists(conn, "users"):
        return

    if _index_exists(conn, "uq_users_tenant_username"):
        return

    row = conn.execute(text("SELECT sql FROM sqlite_master WHERE type='table' AND name='users'")).fetchone()
    if not row or not row[0]:
        return

    sql_orig = row[0].strip()
    sql_stripped = _strip_username_unique_from_create_table(sql_orig)

    create_temp = re.sub(
        r'^CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?:"users"|users)\b',
        "CREATE TABLE users__rebuild_tmp",
        sql_stripped,
        count=1,
        flags=re.IGNORECASE,
    )
    if create_temp == sql_stripped:
        create_temp = sql_stripped.replace(
            "CREATE TABLE IF NOT EXISTS users", "CREATE TABLE IF NOT EXISTS users__rebuild_tmp", 1
        )
    if create_temp == sql_stripped:
        create_temp = sql_stripped.replace("CREATE TABLE users", "CREATE TABLE users__rebuild_tmp", 1)

    fk_raw = conn.execute(text("PRAGMA foreign_keys")).fetchone()
    fk_off = fk_raw[0] if fk_raw is not None else 1
    conn.execute(text("PRAGMA foreign_keys=OFF"))

    try:
        conn.execute(text("DROP TABLE IF EXISTS users__rebuild_tmp"))
        conn.execute(text(create_temp))
        conn.execute(text("INSERT INTO users__rebuild_tmp SELECT * FROM users"))
        conn.execute(text("DROP TABLE users"))
        conn.execute(text("ALTER TABLE users__rebuild_tmp RENAME TO users"))
    finally:
        conn.execute(text(f"PRAGMA foreign_keys={fk_off}"))

    if not _index_exists(conn, "uq_users_tenant_username"):
        conn.execute(
            text(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS uq_users_tenant_username
                ON users(company_id, username)
                WHERE company_id IS NOT NULL
                """
            )
        )
    if not _index_exists(conn, "uq_users_platform_username"):
        conn.execute(
            text(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS uq_users_platform_username
                ON users(username)
                WHERE COALESCE(is_platform_admin, 0) = 1
                """
            )
        )


def apply_sqlite_tenant_auth_migrations(conn) -> None:
    """يُنفَّذ داخل معاملة (BEGIN) على اتصال SQLite."""
    _apply_company_codes(conn)
    _rebuild_users_without_global_username_unique(conn)


def apply_sqlite_tenant_auth_migrations_engine(engine: Any) -> None:
    """للمحركات (main أو registry)."""
    url = str(engine.url)
    if not url.startswith("sqlite"):
        return
    with engine.begin() as conn:
        apply_sqlite_tenant_auth_migrations(conn)
