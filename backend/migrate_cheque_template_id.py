"""إضافة عمود template_id لجدول cheques (نموذج الشيك المستخدم عند الإصدار)."""
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "cheque_printing_v2.db"
if not DB.is_file():
    DB = Path(__file__).resolve().parent.parent / "cheque_printing_v2.db"

conn = sqlite3.connect(str(DB))
c = conn.cursor()
try:
    c.execute("ALTER TABLE cheques ADD COLUMN template_id INTEGER REFERENCES cheque_templates(id)")
    print("Added column: cheques.template_id")
except Exception as e:
    print(f"Skip template_id: {e}")
conn.commit()
conn.close()
print("Done.")
