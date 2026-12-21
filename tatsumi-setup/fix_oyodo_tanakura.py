import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

db = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5c.gpkg'

conn = sqlite3.connect(db)
cur = conn.cursor()

# Drop R-tree triggers
rtree_triggers = [
    'rtree_OR Stations_geom_insert', 'rtree_OR Stations_geom_update6',
    'rtree_OR Stations_geom_update7', 'rtree_OR Stations_geom_update2',
    'rtree_OR Stations_geom_update5', 'rtree_OR Stations_geom_update4',
    'rtree_OR Stations_geom_delete',
]
trigger_sqls = {}
for t in rtree_triggers:
    cur.execute("SELECT sql FROM sqlite_master WHERE type='trigger' AND name=?", (t,))
    row = cur.fetchone()
    if row:
        trigger_sqls[t] = row[0]
        cur.execute(f'DROP TRIGGER IF EXISTS "{t}"')

# Fix Oyodo -> Tanakura on OR Fukushima Line seq 26
cur.execute(
    'UPDATE "OR Stations" SET name_en = ?, name_jp = ? WHERE line_name = "OR Fukushima Line" AND sequence = 26',
    ('Tanakura', '田倉')
)
print(f"Renamed seq 26 to Tanakura")

# Recreate triggers
for t in rtree_triggers:
    if t in trigger_sqls:
        cur.execute(trigger_sqls[t])

conn.commit()
conn.close()
print("Done.")
