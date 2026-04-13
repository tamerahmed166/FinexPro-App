"""
registry_db.py — قاعدة بيانات مستقلة للشركات والمستخدمين
================================================================
تُخزَّن في: backend/registry.db  (منفصلة عن cheque_printing_v2.db)

الهدف:
  - بيانات الشركات والمستخدمين محمية تماماً من تحديثات البرنامج
  - النسخ الاحتياطي للشركات مستقل عن النسخ الاحتياطي التشغيلي
  - عند نشر تحديث جديد: فقط الكود يتغير، registry.db لا تُمس

الوضع الحالي (المرحلة 2):
  - registry.db = نسخة متزامنة من الشركات والمستخدمين
  - قاعدة البيانات الرئيسية تعمل بشكل طبيعي بدون تغيير
  - أي تعديل على شركة/مستخدم يُكتب في كلا المكانين تلقائياً

المراحل القادمة:
  - المرحلة 3: قراءة بيانات الشركات/المستخدمين من registry.db أساساً
  - المرحلة 4: إنشاء company_{id}.db لكل شركة (بيانات تشغيلية معزولة)
"""

from pathlib import Path
from datetime import datetime
from typing import Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# ──────────────────────────────────────────────
# Engine & Session
# ──────────────────────────────────────────────
_REGISTRY_FILE = Path(__file__).resolve().parent / "registry.db"
REGISTRY_FILE = _REGISTRY_FILE  # للعرض في التشخيص

registry_engine = create_engine(
    f"sqlite:///{_REGISTRY_FILE.as_posix()}",
    connect_args={"check_same_thread": False},
)
RegistrySession = sessionmaker(autocommit=False, autoflush=False, bind=registry_engine)


def get_registry_db():
    """FastAPI Dependency — جلسة registry.db"""
    db = RegistrySession()
    try:
        yield db
    finally:
        db.close()


# ──────────────────────────────────────────────
# DDL — إنشاء الجداول
# ──────────────────────────────────────────────
_DDL_COMPANIES = """
CREATE TABLE IF NOT EXISTS companies (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT UNIQUE NOT NULL,
    tax_number      TEXT,
    license_key     TEXT UNIQUE,
    db_file_path    TEXT UNIQUE,
    currency        TEXT DEFAULT 'EGP',
    created_at      DATETIME DEFAULT (datetime('now')),
    is_active       INTEGER DEFAULT 1
)
"""

_DDL_SUBSCRIPTIONS = """
CREATE TABLE IF NOT EXISTS subscriptions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id      INTEGER NOT NULL,
    plan_name       TEXT,
    start_date      DATETIME,
    end_date        DATETIME,
    is_active       INTEGER DEFAULT 1
)
"""

_DDL_LICENSES = """
CREATE TABLE IF NOT EXISTS licenses (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    license_key     TEXT UNIQUE NOT NULL,
    company_id      INTEGER,
    issued_at       DATETIME DEFAULT (datetime('now')),
    expires_at      DATETIME,
    status          TEXT DEFAULT 'valid'
)
"""

_DDL_USERS = """
CREATE TABLE IF NOT EXISTS users (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    username            TEXT    UNIQUE NOT NULL,
    hashed_password     TEXT    NOT NULL,
    full_name           TEXT,
    role                TEXT,
    role_id             INTEGER,
    company_id          INTEGER,
    email               TEXT,
    status              TEXT    DEFAULT 'active',
    is_active           INTEGER DEFAULT 1,
    last_login_at       DATETIME,
    pref_theme          TEXT,
    pref_locale         TEXT,
    is_platform_admin   INTEGER DEFAULT 0,
    created_at          DATETIME DEFAULT (datetime('now'))
)
"""

_DDL_REGISTRY_MIGRATIONS = """
CREATE TABLE IF NOT EXISTS registry_migrations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    version     TEXT    UNIQUE NOT NULL,
    description TEXT,
    applied_at  DATETIME DEFAULT (datetime('now'))
)
"""


def _create_tables():
    """ينشئ جداول registry.db إن لم تكن موجودة."""
    with registry_engine.begin() as conn:
        conn.execute(text(_DDL_COMPANIES))
        conn.execute(text(_DDL_SUBSCRIPTIONS))
        conn.execute(text(_DDL_LICENSES))
        conn.execute(text(_DDL_USERS))
        conn.execute(text(_DDL_REGISTRY_MIGRATIONS))
        conn.execute(text("""
            INSERT OR IGNORE INTO registry_migrations (version, description)
            VALUES ('r001_initial', 'الجداول الأساسية والمشتركين والتراخيص')
        """))


# ──────────────────────────────────────────────
# مزامنة البيانات من DB الرئيسية → registry.db
# ──────────────────────────────────────────────
def _sync_all_from_main(main_engine) -> None:
    """
    يزامن جميع الشركات والمستخدمين من قاعدة البيانات الرئيسية إلى registry.db.
    يُستدعى عند بدء التشغيل فقط.
    يستخدم INSERT OR REPLACE لتجنب التكرار.
    """
    try:
        with main_engine.connect() as src:
            companies = src.execute(text(
                "SELECT id, name, tax_number, currency, created_at FROM companies"
            )).fetchall()

            users = src.execute(text(
                "SELECT id, username, hashed_password, full_name, role, role_id, "
                "company_id, email, status, is_active, last_login_at, "
                "pref_theme, pref_locale, is_platform_admin, created_at FROM users"
            )).fetchall()

        with registry_engine.begin() as dst:
            for c in companies:
                dst.execute(text("""
                    INSERT OR REPLACE INTO companies
                        (id, name, tax_number, currency, created_at)
                    VALUES
                        (:id, :name, :tax_number, :currency, :created_at)
                """), {
                    "id": c[0], "name": c[1], "tax_number": c[2],
                    "currency": c[3], "created_at": _dt(c[4]),
                })

            for u in users:
                dst.execute(text("""
                    INSERT OR REPLACE INTO users
                        (id, username, hashed_password, full_name, role, role_id,
                         company_id, email, status, is_active, last_login_at,
                         pref_theme, pref_locale, is_platform_admin, created_at)
                    VALUES
                        (:id, :username, :hashed_password, :full_name, :role, :role_id,
                         :company_id, :email, :status, :is_active, :last_login_at,
                         :pref_theme, :pref_locale, :is_platform_admin, :created_at)
                """), {
                    "id": u[0], "username": u[1], "hashed_password": u[2],
                    "full_name": u[3], "role": u[4], "role_id": u[5],
                    "company_id": u[6], "email": u[7], "status": u[8],
                    "is_active": u[9], "last_login_at": _dt(u[10]),
                    "pref_theme": u[11], "pref_locale": u[12],
                    "is_platform_admin": u[13], "created_at": _dt(u[14]),
                })

        print(f"[registry] ✓ تزامن: {len(companies)} شركة / {len(users)} مستخدم → registry.db")

    except Exception as exc:
        print(f"[registry] ⚠ تحذير: فشل التزامن الأولي — {exc}")


# ──────────────────────────────────────────────
# sync helpers — تُستدعى من main.py عند CRUD
# ──────────────────────────────────────────────
def sync_company(company_id: int, name: str, tax_number: str,
                 currency: str, created_at=None) -> None:
    """يزامن شركة واحدة إلى registry.db (insert or replace)."""
    try:
        with registry_engine.begin() as conn:
            conn.execute(text("""
                INSERT OR REPLACE INTO companies (id, name, tax_number, currency, created_at)
                VALUES (:id, :name, :tax_number, :currency, :created_at)
            """), {
                "id": company_id, "name": name, "tax_number": tax_number or "",
                "currency": currency or "EGP", "created_at": _dt(created_at),
            })
    except Exception as exc:
        print(f"[registry] ⚠ sync_company({company_id}): {exc}")


def sync_user(user_id: int, username: str, hashed_password: str,
              full_name: str, role: str, role_id, company_id,
              email: str, status: str, is_active: int,
              pref_theme: str, pref_locale: str,
              is_platform_admin: int, created_at=None) -> None:
    """يزامن مستخدماً واحداً إلى registry.db (insert or replace)."""
    try:
        with registry_engine.begin() as conn:
            conn.execute(text("""
                INSERT OR REPLACE INTO users
                    (id, username, hashed_password, full_name, role, role_id,
                     company_id, email, status, is_active,
                     pref_theme, pref_locale, is_platform_admin, created_at)
                VALUES
                    (:id, :username, :hashed_password, :full_name, :role, :role_id,
                     :company_id, :email, :status, :is_active,
                     :pref_theme, :pref_locale, :is_platform_admin, :created_at)
            """), {
                "id": user_id, "username": username,
                "hashed_password": hashed_password, "full_name": full_name,
                "role": role, "role_id": role_id, "company_id": company_id,
                "email": email, "status": status, "is_active": is_active,
                "pref_theme": pref_theme, "pref_locale": pref_locale,
                "is_platform_admin": is_platform_admin, "created_at": _dt(created_at),
            })
    except Exception as exc:
        print(f"[registry] ⚠ sync_user({user_id}): {exc}")


def sync_user_login(user_id: int, last_login_at) -> None:
    """يحدّث وقت آخر تسجيل دخول في registry.db."""
    try:
        with registry_engine.begin() as conn:
            conn.execute(text("""
                UPDATE users SET last_login_at = :ts WHERE id = :id
            """), {"ts": _dt(last_login_at), "id": user_id})
    except Exception as exc:
        print(f"[registry] ⚠ sync_user_login({user_id}): {exc}")


def delete_company(company_id: int) -> None:
    """يحذف شركة من registry.db."""
    try:
        with registry_engine.begin() as conn:
            conn.execute(text("DELETE FROM companies WHERE id = :id"), {"id": company_id})
    except Exception as exc:
        print(f"[registry] ⚠ delete_company({company_id}): {exc}")


def delete_user(user_id: int) -> None:
    """يحذف مستخدماً من registry.db."""
    try:
        with registry_engine.begin() as conn:
            conn.execute(text("DELETE FROM users WHERE id = :id"), {"id": user_id})
    except Exception as exc:
        print(f"[registry] ⚠ delete_user({user_id}): {exc}")


# ──────────────────────────────────────────────
# نقطة الدخول الرئيسية
# ──────────────────────────────────────────────
def init_registry_db(main_engine) -> None:
    """
    ينشئ registry.db، يُنشئ الجداول، ويزامن البيانات من DB الرئيسية.
    يُستدعى مرة واحدة من models.init_db().
    """
    _create_tables()
    _sync_all_from_main(main_engine)
    print(f"[registry] قاعدة سجل الشركات: {REGISTRY_FILE}")


# ──────────────────────────────────────────────
# Utility
# ──────────────────────────────────────────────
def _dt(value) -> Optional[str]:
    """يحوّل DateTime أو string إلى string آمنة لـ SQLite."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    return str(value)[:19] if value else None
