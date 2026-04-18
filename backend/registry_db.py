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
from sqlalchemy import text
from sqlalchemy.orm import sessionmaker

from database.engine_factory import create_db_engine
from database.sqlite_tenant_auth_migration import apply_sqlite_tenant_auth_migrations_engine

# ──────────────────────────────────────────────
# Engine & Session
# ──────────────────────────────────────────────
_REGISTRY_FILE = Path(__file__).resolve().parent / "registry.db"
REGISTRY_FILE = _REGISTRY_FILE  # للعرض في التشخيص


def _registry_database_url() -> str:
    from core.config import settings

    u = (getattr(settings, "REGISTRY_DATABASE_URL", None) or "").strip()
    if u:
        return u
    return f"sqlite:///{_REGISTRY_FILE.as_posix()}"


registry_engine = create_db_engine(_registry_database_url())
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

_DDL_REFRESH_TOKENS = """
CREATE TABLE IF NOT EXISTS refresh_tokens (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    jti             TEXT    UNIQUE NOT NULL,
    user_id         INTEGER NOT NULL,
    family_id       TEXT    NOT NULL,
    expires_at      DATETIME NOT NULL,
    revoked_at      DATETIME,
    created_at      DATETIME DEFAULT (datetime('now'))
)
"""


def _registry_refresh_token_columns(conn) -> None:
    r = conn.execute(
        text("SELECT name FROM sqlite_master WHERE type='table' AND name='refresh_tokens' LIMIT 1")
    ).fetchone()
    if not r:
        return
    rows = conn.execute(text("PRAGMA table_info(refresh_tokens)")).fetchall()
    col_names = {row[1] for row in rows} if rows else set()
    if "user_agent" not in col_names:
        conn.execute(text("ALTER TABLE refresh_tokens ADD COLUMN user_agent TEXT"))


def _registry_add_missing_columns(conn) -> None:
    """
    ترحيل خفيف لـ registry.db: جداول قديمة وُجدت قبل إضافة أعمدة في النماذج.
    CREATE TABLE IF NOT EXISTS لا يضيف أعمدة لجداول موجودة مسبقاً.
    """
    rows = conn.execute(text("PRAGMA table_info(companies)")).fetchall()
    col_names = {r[1] for r in rows} if rows else set()
    if rows and "db_file_path" not in col_names:
        conn.execute(text("ALTER TABLE companies ADD COLUMN db_file_path TEXT"))


def _create_registry_postgres() -> None:
    """إنشاء جداول السجل على PostgreSQL عبر SQLAlchemy + جداول إضافية بسيطة."""
    from database.base import Base
    from models.company import Company
    from models.refresh_token_record import RefreshTokenRecord
    from models.user import User

    tbls = [Company.__table__, User.__table__, RefreshTokenRecord.__table__]
    Base.metadata.create_all(bind=registry_engine, tables=tbls)
    with registry_engine.begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS registry_migrations (
                    id SERIAL PRIMARY KEY,
                    version VARCHAR(128) UNIQUE NOT NULL,
                    description TEXT,
                    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS subscriptions (
                    id SERIAL PRIMARY KEY,
                    company_id INTEGER NOT NULL,
                    plan_name TEXT,
                    start_date TIMESTAMP,
                    end_date TIMESTAMP,
                    is_active INTEGER DEFAULT 1
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS licenses (
                    id SERIAL PRIMARY KEY,
                    license_key TEXT UNIQUE NOT NULL,
                    company_id INTEGER,
                    issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    status TEXT DEFAULT 'valid'
                )
                """
            )
        )
        conn.execute(
            text(
                """
                INSERT INTO registry_migrations (version, description)
                SELECT 'r001_initial', 'الجداول الأساسية والمشتركين والتراخيص'
                WHERE NOT EXISTS (SELECT 1 FROM registry_migrations WHERE version = 'r001_initial')
                """
            )
        )
        conn.execute(
            text(
                """
                INSERT INTO registry_migrations (version, description)
                SELECT 'r002_refresh_tokens', 'جلسات التحقق من التجديد ودوران الرموز'
                WHERE NOT EXISTS (SELECT 1 FROM registry_migrations WHERE version = 'r002_refresh_tokens')
                """
            )
        )
        try:
            conn.execute(text("ALTER TABLE companies ADD COLUMN company_code VARCHAR(32)"))
        except Exception:
            pass
        conn.execute(
            text(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS uq_users_tenant_username_pg
                ON users(company_id, username)
                WHERE company_id IS NOT NULL
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS uq_users_platform_username_pg
                ON users(username)
                WHERE COALESCE(is_platform_admin, 0) = 1
                """
            )
        )


def _create_tables():
    """ينشئ جداول registry.db إن لم تكن موجودة."""
    if registry_engine.dialect.name == "postgresql":
        _create_registry_postgres()
        return
    with registry_engine.begin() as conn:
        conn.execute(text(_DDL_COMPANIES))
        conn.execute(text(_DDL_SUBSCRIPTIONS))
        conn.execute(text(_DDL_LICENSES))
        conn.execute(text(_DDL_USERS))
        conn.execute(text(_DDL_REGISTRY_MIGRATIONS))
        conn.execute(text(_DDL_REFRESH_TOKENS))
        conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS idx_refresh_tokens_user_id ON refresh_tokens(user_id)"
            )
        )
        conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS idx_refresh_tokens_family_id ON refresh_tokens(family_id)"
            )
        )
        _registry_refresh_token_columns(conn)
        conn.execute(text("""
            INSERT OR IGNORE INTO registry_migrations (version, description)
            VALUES ('r001_initial', 'الجداول الأساسية والمشتركين والتراخيص')
        """))
        conn.execute(text("""
            INSERT OR IGNORE INTO registry_migrations (version, description)
            VALUES ('r002_refresh_tokens', 'جلسات التحقق من التجديد ودوران الرموز')
        """))
        _registry_add_missing_columns(conn)


# ──────────────────────────────────────────────
# مزامنة البيانات من DB الرئيسية → registry.db
# ──────────────────────────────────────────────
def _upsert_company_registry(conn, params: dict) -> None:
    if registry_engine.dialect.name == "postgresql":
        conn.execute(
            text(
                """
                INSERT INTO companies (id, name, tax_number, currency, created_at, company_code)
                VALUES (:id, :name, :tax_number, :currency, :created_at, :company_code)
                ON CONFLICT (id) DO UPDATE SET
                    name = EXCLUDED.name,
                    tax_number = EXCLUDED.tax_number,
                    currency = EXCLUDED.currency,
                    created_at = EXCLUDED.created_at,
                    company_code = COALESCE(EXCLUDED.company_code, companies.company_code)
                """
            ),
            params,
        )
    else:
        conn.execute(
            text(
                """
                INSERT OR REPLACE INTO companies (id, name, tax_number, currency, created_at, company_code)
                VALUES (:id, :name, :tax_number, :currency, :created_at, :company_code)
                """
            ),
            params,
        )


def _upsert_user_registry(conn, params: dict) -> None:
    if registry_engine.dialect.name == "postgresql":
        conn.execute(
            text(
                """
                INSERT INTO users (
                    id, username, hashed_password, full_name, role, role_id,
                    company_id, email, status, is_active, last_login_at,
                    pref_theme, pref_locale, is_platform_admin, created_at
                ) VALUES (
                    :id, :username, :hashed_password, :full_name, :role, :role_id,
                    :company_id, :email, :status, :is_active, :last_login_at,
                    :pref_theme, :pref_locale, :is_platform_admin, :created_at
                )
                ON CONFLICT (id) DO UPDATE SET
                    username = EXCLUDED.username,
                    hashed_password = EXCLUDED.hashed_password,
                    full_name = EXCLUDED.full_name,
                    role = EXCLUDED.role,
                    role_id = EXCLUDED.role_id,
                    company_id = EXCLUDED.company_id,
                    email = EXCLUDED.email,
                    status = EXCLUDED.status,
                    is_active = EXCLUDED.is_active,
                    last_login_at = EXCLUDED.last_login_at,
                    pref_theme = EXCLUDED.pref_theme,
                    pref_locale = EXCLUDED.pref_locale,
                    is_platform_admin = EXCLUDED.is_platform_admin,
                    created_at = EXCLUDED.created_at
                """
            ),
            params,
        )
    else:
        conn.execute(
            text(
                """
                INSERT OR REPLACE INTO users
                    (id, username, hashed_password, full_name, role, role_id,
                     company_id, email, status, is_active, last_login_at,
                     pref_theme, pref_locale, is_platform_admin, created_at)
                VALUES
                    (:id, :username, :hashed_password, :full_name, :role, :role_id,
                     :company_id, :email, :status, :is_active, :last_login_at,
                     :pref_theme, :pref_locale, :is_platform_admin, :created_at)
                """
            ),
            params,
        )


def _sync_all_from_main(main_engine) -> None:
    """
    يزامن جميع الشركات والمستخدمين من قاعدة البيانات الرئيسية إلى registry.db.
    يُستدعى عند بدء التشغيل فقط.
    يستخدم INSERT OR REPLACE لتجنب التكرار.
    """
    if main_engine is None:
        return
    try:
        with main_engine.connect() as src:
            try:
                companies = src.execute(
                    text(
                        "SELECT id, name, tax_number, currency, created_at, company_code FROM companies"
                    )
                ).fetchall()
            except Exception:
                companies = src.execute(
                    text("SELECT id, name, tax_number, currency, created_at FROM companies")
                ).fetchall()
                companies = [(*c, None) for c in companies]

            users = src.execute(text(
                "SELECT id, username, hashed_password, full_name, role, role_id, "
                "company_id, email, status, is_active, last_login_at, "
                "pref_theme, pref_locale, is_platform_admin, created_at FROM users"
            )).fetchall()

        with registry_engine.begin() as dst:
            for c in companies:
                cc = c[5] if len(c) > 5 else None
                _upsert_company_registry(
                    dst,
                    {
                        "id": c[0],
                        "name": c[1],
                        "tax_number": c[2],
                        "currency": c[3],
                        "created_at": _dt(c[4]),
                        "company_code": cc,
                    },
                )

            for u in users:
                _upsert_user_registry(
                    dst,
                    {
                        "id": u[0],
                        "username": u[1],
                        "hashed_password": u[2],
                        "full_name": u[3],
                        "role": u[4],
                        "role_id": u[5],
                        "company_id": u[6],
                        "email": u[7],
                        "status": u[8],
                        "is_active": u[9],
                        "last_login_at": _dt(u[10]),
                        "pref_theme": u[11],
                        "pref_locale": u[12],
                        "is_platform_admin": u[13],
                        "created_at": _dt(u[14]),
                    },
                )

        print(f"[registry] ✓ تزامن: {len(companies)} شركة / {len(users)} مستخدم → registry.db")

    except Exception as exc:
        print(f"[registry] ⚠ تحذير: فشل التزامن الأولي — {exc}")


# ──────────────────────────────────────────────
# sync helpers — تُستدعى من main.py عند CRUD
# ──────────────────────────────────────────────
def sync_company(
    company_id: int,
    name: str,
    tax_number: str,
    currency: str,
    created_at=None,
    company_code: Optional[str] = None,
) -> None:
    """يزامن شركة واحدة إلى registry.db (insert or replace)."""
    try:
        with registry_engine.begin() as conn:
            _upsert_company_registry(
                conn,
                {
                    "id": company_id,
                    "name": name,
                    "tax_number": tax_number or "",
                    "currency": currency or "EGP",
                    "created_at": _dt(created_at),
                    "company_code": company_code,
                },
            )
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
            _upsert_user_registry(
                conn,
                {
                    "id": user_id,
                    "username": username,
                    "hashed_password": hashed_password,
                    "full_name": full_name,
                    "role": role,
                    "role_id": role_id,
                    "company_id": company_id,
                    "email": email,
                    "status": status,
                    "is_active": is_active,
                    "pref_theme": pref_theme,
                    "pref_locale": pref_locale,
                    "is_platform_admin": is_platform_admin,
                    "created_at": _dt(created_at),
                },
            )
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
    apply_sqlite_tenant_auth_migrations_engine(registry_engine)
    _sync_all_from_main(main_engine)
    print(f"[registry] السجل: {_registry_database_url()}")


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
