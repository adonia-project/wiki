import sqlite3, sys, re
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
tbl = '00_OKAMI METRO STATIOND'

conn = sqlite3.connect(path)
cur = conn.cursor()

# Drop triggers
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'rtree_%'")
triggers = cur.fetchall()
trigger_sqls = {}
for t_name, t_sql in triggers:
    trigger_sqls[t_name] = t_sql
    cur.execute(f'DROP TRIGGER IF EXISTS "{t_name}"')

tag_pattern = re.compile(r'\([A-Z]\)')

# Get all stations
cur.execute(f'SELECT rowid, name_en, line_code FROM "{tbl}"')
rows = cur.fetchall()

fixed = 0
for rowid, name_en, line_code in rows:
    if not name_en or not line_code:
        continue
    has_tag = bool(tag_pattern.search(name_en))
    if not has_tag:
        new_name = f"{name_en} ({line_code})"
        cur.execute(f'UPDATE "{tbl}" SET name_en = ? WHERE rowid = ?', (new_name, rowid))
        fixed += 1
        print(f"  {name_en:<35s} -> {new_name}")

# Recreate triggers
for t_name, t_sql in trigger_sqls.items():
    cur.execute(t_sql)

conn.commit()
conn.close()
print(f"\nFixed {fixed} stations.")
