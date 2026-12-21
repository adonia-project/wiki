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

# Rename Kawanuma -> "LINE NAME Kawanuma" based on its line_name
cur.execute('SELECT line_name, sequence, name_jp FROM "Private Railways Stations" WHERE name_en = "Kawanuma"')
rows = cur.fetchall()
print(f"Found {len(rows)} Kawanuma station(s)")
for line, seq, jp in rows:
    new_name = f"{line} Kawanuma"
    print(f"  {line} seq={seq} -> {new_name}")
    cur.execute(
        'UPDATE "Private Railways Stations" SET name_en = ? WHERE line_name = ? AND sequence = ?',
        (new_name, line, seq)
    )

# Recreate triggers
for t_name, t_sql in trigger_sqls.items():
    cur.execute(t_sql)

conn.commit()
conn.close()
print("Done.")
