"""تفعيل is_platform_admin لمستخدم.

  python set_platform_admin.py
  python set_platform_admin.py Tamer
"""
import sqlite3
import sys

# إن لم تمرّر اسماً من سطر الأوامر، يُستخدم هذا:
DEFAULT_USERNAME = "Tamer"


def ensure_platform_admin_column(conn: sqlite3.Connection) -> None:
    """يضيف العمود إن لم يكن موجوداً (قواعد قديمة قبل ترقية التطبيق)."""
    cols = [r[1] for r in conn.execute("PRAGMA table_info(users)").fetchall()]
    if "is_platform_admin" in cols:
        return
    conn.execute("ALTER TABLE users ADD COLUMN is_platform_admin INTEGER DEFAULT 0")
    conn.commit()
    print("تمت إضافة العمود is_platform_admin إلى جدول users.")


def main():
    username = (sys.argv[1] if len(sys.argv) > 1 else DEFAULT_USERNAME).strip()
    conn = sqlite3.connect("cheque_printing_v2.db")
    ensure_platform_admin_column(conn)
    cur = conn.execute(
        "UPDATE users SET is_platform_admin = 1 WHERE username = ?",
        (username,),
    )
    conn.commit()
    n = cur.rowcount
    conn.close()
    if n == 0:
        print(f"لم يُعثر على مستخدم باسم: {username!r}")
        sys.exit(1)
    print(f"تم تفعيل مدير المنصة للمستخدم: {username} ({n} صف)")


if __name__ == "__main__":
    main()
