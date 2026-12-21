import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'

conn = sqlite3.connect(path)
cur = conn.cursor()

# Check for R-tree triggers
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'rtree_%'")
triggers = cur.fetchall()
trigger_sqls = {}
for t_name, t_sql in triggers:
    trigger_sqls[t_name] = t_sql
    cur.execute(f'DROP TRIGGER IF EXISTS "{t_name}"')
    print(f"  Dropped: {t_name}")

# Set Oyodo as hub
cur.execute(
    'UPDATE "Private Railways Stations" SET is_hub = 1, hub_info = ? WHERE name_en = "Oyodo" AND line_name = "Fukukyu Tomioka Line"',
    ('Fukukyu Tomioka Line terminus',)
)
print(f"  Updated Oyodo: is_hub=1")

# Recreate triggers
for t_name, t_sql in trigger_sqls.items():
    cur.execute(t_sql)
    print(f"  Recreated: {t_name}")

conn.commit()

# Verify
cur.execute('SELECT name_en, is_hub, hub_info FROM "Private Railways Stations" WHERE name_en = "Oyodo"')
r = cur.fetchone()
print(f"\n  Oyodo: is_hub={r[1]}, hub_info={r[2]}")

conn.close()
print("Done.")
