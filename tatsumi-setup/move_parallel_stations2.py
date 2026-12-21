import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

db_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'

conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Step 0: Save and drop R-tree triggers (they use ST_IsEmpty which isn't available in plain sqlite3)
rtree_triggers = [
    'rtree_OR Stations_geom_insert',
    'rtree_OR Stations_geom_update6',
    'rtree_OR Stations_geom_update7',
    'rtree_OR Stations_geom_update2',
    'rtree_OR Stations_geom_update5',
    'rtree_OR Stations_geom_update4',
    'rtree_OR Stations_geom_delete',
]

trigger_sqls = {}
for t in rtree_triggers:
    cur.execute("SELECT sql FROM sqlite_master WHERE type='trigger' AND name=?", (t,))
    row = cur.fetchone()
    if row:
        trigger_sqls[t] = row[0]
        cur.execute(f"DROP TRIGGER IF EXISTS \"{t}\"")
        print(f"  Dropped trigger: {t}")

# Step 1: Get target geometry blobs and metadata from Main Line stations
targets = {}
for name, fid in [('Hozumi-Oiwake', 96), ('Motomachi', 98), ('Kairyugawa', 99), ('Minami Isaniwa', 100)]:
    cur.execute('SELECT geom, name_jp, dist_from_chuo_km, municipality, prefecture, prefecture_iso FROM "OR Stations" WHERE fid = ?', (fid,))
    r = cur.fetchone()
    targets[name] = {'geom': r[0], 'name_jp': r[1], 'dist': r[2], 'muni': r[3], 'pref': r[4], 'pref_iso': r[5]}

# Step 2: Move 3 Loop Line stations
moves = [
    (15, 'Hozumi-Oiwake', 2.0),
    (3, 'Motomachi', 6.0),
    (4, 'Kairyugawa', 9.0),
]

for fid, new_name, seq in moves:
    t = targets[new_name]
    cur.execute(
        'UPDATE "OR Stations" SET name_en = ?, name_jp = ?, geom = ? WHERE fid = ?',
        (new_name, t['name_jp'], t['geom'], fid)
    )
    print(f"  Updated fid={fid}: -> {new_name}")

# Step 3: Renumber Loop stations seq 10+ to 11+
cur.execute(
    'UPDATE "OR Stations" SET sequence = sequence + 1 '
    'WHERE line_name = "OR Okami Loop Line" AND sequence >= 10.0'
)
print(f"  Renumbered Loop stations seq 10-15 -> 11-16")

# Step 4: Insert new station at Minami Isaniwa
cur.execute('SELECT MAX(fid) FROM "OR Stations"')
max_fid = cur.fetchone()[0]
new_fid = max_fid + 1

mi = targets['Minami Isaniwa']
cur.execute(
    'INSERT INTO "OR Stations" (fid, geom, station_id, line_name, sequence, dist_from_chuo_km, '
    'is_hub, hub_info, metro_interchange, shinkansen_interchange, or_interchange, '
    'name_en, name_jp, municipality, prefecture, prefecture_iso) '
    'VALUES (?, ?, ?, "OR Okami Loop Line", 10.0, ?, 0, "", "", "", "OR Main Line", ?, ?, ?, ?, ?)',
    (new_fid, mi['geom'], float(new_fid), mi['dist'], 'Minami Isaniwa', mi['name_jp'],
     mi['muni'], mi['pref'], mi['pref_iso'])
)
print(f"  Inserted new station: fid={new_fid}, seq=10, name=Minami Isaniwa")

# Step 5: Recreate R-tree triggers
for t in rtree_triggers:
    if t in trigger_sqls:
        cur.execute(trigger_sqls[t])
        print(f"  Recreated trigger: {t}")

# Update feature count
cur.execute("UPDATE gpkg_ogr_contents SET feature_count = (SELECT COUNT(*) FROM \"OR Stations\") WHERE lower(table_name) = lower('OR Stations')")

conn.commit()

# Verify
print("\n=== VERIFICATION: OR Okami Loop Line ===")
cur.execute('SELECT fid, sequence, name_en, name_jp FROM "OR Stations" WHERE line_name = "OR Okami Loop Line" ORDER BY sequence')
for r in cur.fetchall():
    print(f"  fid={r[0]:>3}  seq={int(r[1]):>2}  {r[2]:<25s}  {r[3]}")

cur.execute('SELECT COUNT(*) FROM "OR Stations"')
total = cur.fetchone()[0]
print(f"\nTotal OR stations: {total}")

conn.close()
print("Done.")
