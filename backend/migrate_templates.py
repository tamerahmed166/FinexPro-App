import sqlite3

conn = sqlite3.connect('cheque_printing_v2.db')
c = conn.cursor()

columns = [
    ('name', 'VARCHAR'),
    ('description', 'VARCHAR'),
    ('icon', 'VARCHAR'),
    ('cheque_width', 'FLOAT'),
    ('cheque_height', 'FLOAT'),
    ('is_default', 'INTEGER'),
]

for col, col_type in columns:
    try:
        c.execute(f'ALTER TABLE cheque_templates ADD COLUMN {col} {col_type}')
        print(f'Added column: {col}')
    except Exception as e:
        print(f'Skip {col}: {e}')

try:
    c.execute('ALTER TABLE banks ADD COLUMN code VARCHAR')
    print('Added code column to banks')
except Exception as e:
    print(f'Skip code: {e}')

# Set defaults for existing rows
c.execute("UPDATE cheque_templates SET name = 'النموذج الافتراضي' WHERE name IS NULL")
c.execute("UPDATE cheque_templates SET icon = 'file-text' WHERE icon IS NULL")
c.execute("UPDATE cheque_templates SET cheque_width = 800.0 WHERE cheque_width IS NULL")
c.execute("UPDATE cheque_templates SET cheque_height = 356.0 WHERE cheque_height IS NULL")
c.execute("UPDATE cheque_templates SET is_default = 1 WHERE is_default IS NULL")
print('Set defaults on existing templates')

# Link templates to banks via banks.template_id (old FK column approach)
try:
    c.execute("SELECT id, template_id FROM banks WHERE template_id IS NOT NULL")
    rows = c.fetchall()
    for bank_id, tmpl_id in rows:
        c.execute("UPDATE cheque_templates SET bank_id = ? WHERE id = ?", (bank_id, tmpl_id))
    print(f'Linked {len(rows)} templates to banks')
except Exception as e:
    print(f'Migration note: {e}')

conn.commit()
conn.close()
print('Migration complete.')
