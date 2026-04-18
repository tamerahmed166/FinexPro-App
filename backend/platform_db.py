"""
platform_db.py — قاعدة بيانات المنصة (RBAC)
================================================================
تُخزَّن في: backend/platform.db  (منفصلة عن cheque_printing_v2.db)

الهدف:
  - بيانات الأدوار والصلاحيات (RBAC) مستقلة عن بيانات الشركات
  - هذه البيانات تُشحَن مع البرنامج وتتغير مع تحديثاته فقط
  - عند نشر تحديث: platform.db تُحدَّث ببيانات الأدوار الجديدة
  - لا تتأثر بيانات الشركات (registry.db) أو التشغيل (cheque_printing_v2.db) أبداً

الوضع الحالي (المرحلة 3):
  - platform.db = نسخة متزامنة من جداول roles + permissions + role_permissions
  - قاعدة البيانات الرئيسية تعمل بشكل طبيعي بدون تغيير
  - أي تعديل على الصلاحيات يُكتب في كلا المكانين تلقائياً

المراحل القادمة:
  - المرحلة 4: قراءة RBAC من platform.db مباشرةً
  - المرحلة 5: إنشاء company_{id}.db لكل شركة (بيانات تشغيلية معزولة)
"""

from pathlib import Path
from typing import Optional
from sqlalchemy import inspect, text
from sqlalchemy.orm import sessionmaker

from database.engine_factory import create_db_engine

# ──────────────────────────────────────────────
# Engine & Session
# ──────────────────────────────────────────────
_PLATFORM_FILE = Path(__file__).resolve().parent / "platform.db"
PLATFORM_FILE = _PLATFORM_FILE  # للعرض في التشخيص


def _platform_database_url() -> str:
    from core.config import settings

    u = (getattr(settings, "PLATFORM_DATABASE_URL", None) or "").strip()
    if u:
        return u
    return f"sqlite:///{_PLATFORM_FILE.as_posix()}"


platform_engine = create_db_engine(_platform_database_url())
PlatformSession = sessionmaker(autocommit=False, autoflush=False, bind=platform_engine)


def get_platform_db():
    """FastAPI Dependency — جلسة platform.db"""
    db = PlatformSession()
    try:
        yield db
    finally:
        db.close()


# ──────────────────────────────────────────────
# DDL — إنشاء الجداول
# ──────────────────────────────────────────────
_DDL_ROLES = """
CREATE TABLE IF NOT EXISTS roles (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL,
    slug    TEXT UNIQUE NOT NULL
)
"""

_DDL_PERMISSIONS = """
CREATE TABLE IF NOT EXISTS permissions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    key         TEXT UNIQUE NOT NULL,
    label_en    TEXT,
    label_ar    TEXT,
    group_name  TEXT
)
"""

_DDL_ROLE_PERMISSIONS = """
CREATE TABLE IF NOT EXISTS role_permissions (
    role_id         INTEGER NOT NULL,
    permission_id   INTEGER NOT NULL,
    PRIMARY KEY (role_id, permission_id)
)
"""

_DDL_PLATFORM_ADMINS = """
CREATE TABLE IF NOT EXISTS platform_admins (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    username    TEXT UNIQUE NOT NULL,
    password    TEXT NOT NULL,
    created_at  DATETIME DEFAULT (datetime('now'))
)
"""

_DDL_PLATFORM_SETTINGS = """
CREATE TABLE IF NOT EXISTS platform_settings (
    key     TEXT PRIMARY KEY,
    value   TEXT,
    updated_at DATETIME DEFAULT (datetime('now'))
)
"""

_DDL_SCHEMA_MIGRATIONS = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    version     TEXT UNIQUE NOT NULL,
    description TEXT,
    applied_at  DATETIME DEFAULT (datetime('now'))
)
"""

_DDL_APP_VERSION = """
CREATE TABLE IF NOT EXISTS app_version (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    version TEXT NOT NULL,
    release_date DATETIME DEFAULT (datetime('now'))
)
"""


def _fix_role_permissions_schema(conn) -> None:
    """
    إذا كان جدول role_permissions يحتوي على عمود 'id' زائد (هيكل قديم)
    يُعيد بناءه بالهيكل الصحيح (مفتاح مركّب فقط).
    """
    rows = conn.execute(text("PRAGMA table_info(role_permissions)")).fetchall()
    if not rows:
        return
    col_names = [r[1] for r in rows]
    if "id" in col_names:
        conn.execute(text("ALTER TABLE role_permissions RENAME TO role_permissions_old"))
        conn.execute(text(_DDL_ROLE_PERMISSIONS))
        conn.execute(text("""
            INSERT OR IGNORE INTO role_permissions (role_id, permission_id)
            SELECT role_id, permission_id FROM role_permissions_old
        """))
        conn.execute(text("DROP TABLE role_permissions_old"))
        print("[platform] ✓ تصحيح هيكل role_permissions (إزالة عمود id الزائد)")


def _create_platform_postgres() -> None:
    """تهيئة جداول المنصة على PostgreSQL."""
    with platform_engine.begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS roles (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    slug TEXT UNIQUE NOT NULL
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS permissions (
                    id SERIAL PRIMARY KEY,
                    key TEXT UNIQUE NOT NULL,
                    label_en TEXT,
                    label_ar TEXT,
                    group_name TEXT
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS role_permissions (
                    role_id INTEGER NOT NULL,
                    permission_id INTEGER NOT NULL,
                    PRIMARY KEY (role_id, permission_id)
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS platform_admins (
                    id SERIAL PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS platform_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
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
                CREATE TABLE IF NOT EXISTS app_version (
                    id SERIAL PRIMARY KEY,
                    version TEXT NOT NULL,
                    release_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
        )
        conn.execute(
            text(
                """
                INSERT INTO schema_migrations (version, description)
                SELECT 'p001_initial', 'الجداول الأساسية والمؤسسية للمنصة'
                WHERE NOT EXISTS (SELECT 1 FROM schema_migrations WHERE version = 'p001_initial')
                """
            )
        )
        conn.execute(
            text(
                """
                INSERT INTO app_version (version)
                SELECT '2.4.0'
                WHERE NOT EXISTS (SELECT 1 FROM app_version LIMIT 1)
                """
            )
        )


def _create_tables():
    """ينشئ جداول platform.db إن لم تكن موجودة، ويصحح الهيكل القديم إن وُجد."""
    if platform_engine.dialect.name == "postgresql":
        _create_platform_postgres()
        return
    with platform_engine.begin() as conn:
        conn.execute(text(_DDL_ROLES))
        conn.execute(text(_DDL_PERMISSIONS))
        conn.execute(text(_DDL_ROLE_PERMISSIONS))
        conn.execute(text(_DDL_PLATFORM_ADMINS))
        conn.execute(text(_DDL_PLATFORM_SETTINGS))
        conn.execute(text(_DDL_SCHEMA_MIGRATIONS))
        conn.execute(text(_DDL_APP_VERSION))
        
        conn.execute(text("""
            INSERT OR IGNORE INTO schema_migrations (version, description)
            VALUES ('p001_initial', 'الجداول الأساسية والمؤسسية للمنصة')
        """))
        
        conn.execute(text("""
            INSERT OR IGNORE INTO app_version (version) VALUES ('2.4.0')
        """))
        
        _fix_role_permissions_schema(conn)


# ──────────────────────────────────────────────
# مزامنة البيانات من DB الرئيسية → platform.db
# ──────────────────────────────────────────────
def _sync_all_from_main(main_engine) -> None:
    """
    يزامن جميع بيانات RBAC من قاعدة البيانات الرئيسية إلى platform.db.
    يُستدعى عند بدء التشغيل فقط.
    يستخدم INSERT OR REPLACE لتجنب التكرار.
    """
    if main_engine is None:
        return
    try:
        insp = inspect(main_engine)
        main_tables = set(insp.get_table_names())
        needed = {"roles", "permissions", "role_permissions"}
        if not needed.issubset(main_tables):
            print(
                "[platform] skip legacy RBAC sync: DATABASE_URL has no roles/permissions tables "
                "(normal when finexpro.db is empty or without RBAC; platform.db is the source of truth)."
            )
            return
        with main_engine.connect() as src:
            roles = src.execute(text("SELECT id, name, slug FROM roles")).fetchall()
            permissions = src.execute(text(
                "SELECT id, key, label_en, label_ar, group_name FROM permissions"
            )).fetchall()
            role_perms = src.execute(text(
                "SELECT role_id, permission_id FROM role_permissions"
            )).fetchall()

        with platform_engine.begin() as dst:
            for r in roles:
                if platform_engine.dialect.name == "postgresql":
                    dst.execute(
                        text(
                            """
                            INSERT INTO roles (id, name, slug)
                            VALUES (:id, :name, :slug)
                            ON CONFLICT (id) DO UPDATE SET
                                name = EXCLUDED.name,
                                slug = EXCLUDED.slug
                            """
                        ),
                        {"id": r[0], "name": r[1], "slug": r[2]},
                    )
                else:
                    dst.execute(
                        text(
                            """
                            INSERT OR REPLACE INTO roles (id, name, slug)
                            VALUES (:id, :name, :slug)
                            """
                        ),
                        {"id": r[0], "name": r[1], "slug": r[2]},
                    )

            for p in permissions:
                if platform_engine.dialect.name == "postgresql":
                    dst.execute(
                        text(
                            """
                            INSERT INTO permissions (id, key, label_en, label_ar, group_name)
                            VALUES (:id, :key, :label_en, :label_ar, :group_name)
                            ON CONFLICT (id) DO UPDATE SET
                                key = EXCLUDED.key,
                                label_en = EXCLUDED.label_en,
                                label_ar = EXCLUDED.label_ar,
                                group_name = EXCLUDED.group_name
                            """
                        ),
                        {
                            "id": p[0],
                            "key": p[1],
                            "label_en": p[2],
                            "label_ar": p[3],
                            "group_name": p[4],
                        },
                    )
                else:
                    dst.execute(
                        text(
                            """
                            INSERT OR REPLACE INTO permissions
                                (id, key, label_en, label_ar, group_name)
                            VALUES
                                (:id, :key, :label_en, :label_ar, :group_name)
                            """
                        ),
                        {
                            "id": p[0],
                            "key": p[1],
                            "label_en": p[2],
                            "label_ar": p[3],
                            "group_name": p[4],
                        },
                    )

            for rp in role_perms:
                if platform_engine.dialect.name == "postgresql":
                    dst.execute(
                        text(
                            """
                            INSERT INTO role_permissions (role_id, permission_id)
                            VALUES (:role_id, :permission_id)
                            ON CONFLICT (role_id, permission_id) DO NOTHING
                            """
                        ),
                        {"role_id": rp[0], "permission_id": rp[1]},
                    )
                else:
                    dst.execute(
                        text(
                            """
                            INSERT OR REPLACE INTO role_permissions (role_id, permission_id)
                            VALUES (:role_id, :permission_id)
                            """
                        ),
                        {"role_id": rp[0], "permission_id": rp[1]},
                    )

        print(
            f"[platform] ✓ تزامن: {len(roles)} دور / "
            f"{len(permissions)} صلاحية / {len(role_perms)} ربط → platform.db"
        )

    except Exception as exc:
        print(f"[platform] ⚠ تحذير: فشل التزامن الأولي — {exc}")


# ──────────────────────────────────────────────
# sync helpers — تُستدعى من main.py عند CRUD
# ──────────────────────────────────────────────
def sync_role(role_id: int, name: str, slug: str) -> None:
    """يزامن دوراً واحداً إلى platform.db (insert or replace)."""
    try:
        with platform_engine.begin() as conn:
            if platform_engine.dialect.name == "postgresql":
                conn.execute(
                    text(
                        """
                        INSERT INTO roles (id, name, slug)
                        VALUES (:id, :name, :slug)
                        ON CONFLICT (id) DO UPDATE SET
                            name = EXCLUDED.name,
                            slug = EXCLUDED.slug
                        """
                    ),
                    {"id": role_id, "name": name, "slug": slug},
                )
            else:
                conn.execute(
                    text(
                        """
                        INSERT OR REPLACE INTO roles (id, name, slug)
                        VALUES (:id, :name, :slug)
                        """
                    ),
                    {"id": role_id, "name": name, "slug": slug},
                )
    except Exception as exc:
        print(f"[platform] ⚠ sync_role({role_id}): {exc}")


def sync_permission(perm_id: int, key: str, label_en: str,
                    label_ar: str, group_name: str) -> None:
    """يزامن صلاحية واحدة إلى platform.db (insert or replace)."""
    try:
        with platform_engine.begin() as conn:
            params = {
                "id": perm_id,
                "key": key,
                "label_en": label_en,
                "label_ar": label_ar,
                "group_name": group_name,
            }
            if platform_engine.dialect.name == "postgresql":
                conn.execute(
                    text(
                        """
                        INSERT INTO permissions (id, key, label_en, label_ar, group_name)
                        VALUES (:id, :key, :label_en, :label_ar, :group_name)
                        ON CONFLICT (id) DO UPDATE SET
                            key = EXCLUDED.key,
                            label_en = EXCLUDED.label_en,
                            label_ar = EXCLUDED.label_ar,
                            group_name = EXCLUDED.group_name
                        """
                    ),
                    params,
                )
            else:
                conn.execute(
                    text(
                        """
                        INSERT OR REPLACE INTO permissions
                            (id, key, label_en, label_ar, group_name)
                        VALUES (:id, :key, :label_en, :label_ar, :group_name)
                        """
                    ),
                    params,
                )
    except Exception as exc:
        print(f"[platform] ⚠ sync_permission({perm_id}): {exc}")


def sync_role_permissions(role_id: int, permission_ids: list) -> None:
    """
    يزامن صلاحيات دور كامل في platform.db.
    يحذف الروابط القديمة ويُعيد الكتابة.
    """
    try:
        with platform_engine.begin() as conn:
            conn.execute(text(
                "DELETE FROM role_permissions WHERE role_id = :rid"
            ), {"rid": role_id})
            for pid in permission_ids:
                if platform_engine.dialect.name == "postgresql":
                    conn.execute(
                        text(
                            """
                            INSERT INTO role_permissions (role_id, permission_id)
                            VALUES (:role_id, :permission_id)
                            ON CONFLICT (role_id, permission_id) DO NOTHING
                            """
                        ),
                        {"role_id": role_id, "permission_id": pid},
                    )
                else:
                    conn.execute(
                        text(
                            """
                            INSERT OR IGNORE INTO role_permissions (role_id, permission_id)
                            VALUES (:role_id, :permission_id)
                            """
                        ),
                        {"role_id": role_id, "permission_id": pid},
                    )
    except Exception as exc:
        print(f"[platform] ⚠ sync_role_permissions(role={role_id}): {exc}")


def delete_role(role_id: int) -> None:
    """يحذف دوراً وروابطه من platform.db."""
    try:
        with platform_engine.begin() as conn:
            conn.execute(text(
                "DELETE FROM role_permissions WHERE role_id = :id"
            ), {"id": role_id})
            conn.execute(text("DELETE FROM roles WHERE id = :id"), {"id": role_id})
    except Exception as exc:
        print(f"[platform] ⚠ delete_role({role_id}): {exc}")


# ──────────────────────────────────────────────
# نقطة الدخول الرئيسية
# ──────────────────────────────────────────────
def init_platform_db(main_engine) -> None:
    """
    ينشئ platform.db، يُنشئ الجداول، ويزامن بيانات RBAC من DB الرئيسية.
    يُستدعى مرة واحدة من models.init_db().
    """
    _create_tables()
    _sync_all_from_main(main_engine)
    print(f"[platform] المنصة: {_platform_database_url()}")
