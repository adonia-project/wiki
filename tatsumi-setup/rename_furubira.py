import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'

conn = sqlite3.connect(path)
cur = conn.cursor()

# Drop triggers
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'rtree_%'")
triggers = cur.fetchall()
trigger_sqls = {}
for t_name, t_sql in triggers:
    trigger_sqls[t_name] = t_sql
    cur.execute(f'DROP TRIGGER IF EXISTS "{t_name}"')

# Rename Furubira -> Naraha
cur.execute(
    'UPDATE "Private Railways Stations" SET name_en = ?, name_jp = ? WHERE name_en = "Furubira"',
    ('Naraha', '楢葉')
)
print(f"Renamed Furubira -> Naraha")

# Recreate triggers
for t_name, t_sql in trigger_sqls.items():
    cur.execute(t_sql)

conn.commit()

# Verify
cur.execute('SELECT name_en, line_name, sequence FROM "Private Railways Stations" WHERE name_en = "Naraha"')
for r in cur.fetchall():
    print(f"  {r}")

conn.close()
print("Done.")
