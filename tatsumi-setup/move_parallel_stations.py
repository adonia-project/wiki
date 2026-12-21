import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

db_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'

conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Get the geometry blobs and name_jp from Main Line stations
targets = {
    'Hozumi-Oiwake': {'fid': 96, 'name_jp': None, 'geom': None},
    'Motomachi': {'fid': 98, 'name_jp': None, 'geom': None},
    'Kairyugawa': {'fid': 99, 'name_jp': None, 'geom': None},
    'Minami Isaniwa': {'fid': 100, 'name_jp': None, 'geom': None, 'dist': None, 'muni': None, 'pref': None, 'pref_iso': None},
}

for name, info in targets.items():
    cur.execute('SELECT geom, name_jp, dist_from_chuo_km, municipality, prefecture, prefecture_iso FROM "OR Stations" WHERE fid = ?', (info['fid'],))
    r = cur.fetchone()
    info['geom'] = r[0]
    info['name_jp'] = r[1]
    info['dist'] = r[2]
    info['muni'] = r[3]
    info['pref'] = r[4]
    info['pref_iso'] = r[5]
    print(f"  {name}: jp={r[1]}, dist={r[2]}, muni={r[3]}")

# Step 1: Move 3 Loop Line stations
moves = [
    (15, 'Yui-tani', 'Hozumi-Oiwake', 2.0),      # fid, old_name, new_name, seq
    (3, 'Iroha', 'Motomachi', 6.0),
    (4, 'Takagawa', 'Kairyugawa', 9.0),
]

for fid, old_name, new_name, seq in moves:
    target = targets[new_name]
    cur.execute(
        'UPDATE "OR Stations" SET name_en = ?, name_jp = ?, geom = ? WHERE fid = ?',
        (new_name, target['name_jp'], target['geom'], fid)
    )
    print(f"  Updated fid={fid}: {old_name} -> {new_name} (geom + name_jp copied from Main Line)")

# Step 2: Add new Loop station at Minami Isaniwa
# Need to renumber Loop stations from seq 10 onwards to seq 11+
# First, get the max fid for the new station
cur.execute('SELECT MAX(fid) FROM "OR Stations"')
max_fid = cur.fetchone()[0]
new_fid = max_fid + 1

# Renumber existing Loop stations seq 10-15 to 11-16
cur.execute(
    'UPDATE "OR Stations" SET sequence = sequence + 1 '
    'WHERE line_name = "OR Okami Loop Line" AND sequence >= 10.0'
)
print(f"  Renumbered Loop stations seq 10-15 -> 11-16")

# Insert new station
mi = targets['Minami Isaniwa']
cur.execute(
    'INSERT INTO "OR Stations" (fid, geom, station_id, line_name, sequence, dist_from_chuo_km, '
    'is_hub, hub_info, metro_interchange, shinkansen_interchange, or_interchange, '
    'name_en, name_jp, municipality, prefecture, prefecture_iso) '
    'VALUES (?, ?, ?, "OR Okami Loop Line", 10.0, ?, 0, "", "", "", "", ?, ?, ?, ?, ?)',
    (new_fid, mi['geom'], float(new_fid), mi['dist'], 'Minami Isaniwa', mi['name_jp'],
     mi['muni'], mi['pref'], mi['pref_iso'])
)
print(f"  Inserted new station: fid={new_fid}, seq=10, name=Minami Isaniwa")

conn.commit()

# Verify
print("\n=== VERIFICATION: OR Okami Loop Line ===")
cur.execute('SELECT fid, sequence, name_en, name_jp FROM "OR Stations" WHERE line_name = "OR Okami Loop Line" ORDER BY sequence')
for r in cur.fetchall():
    print(f"  fid={r[0]:>3}  seq={int(r[1]):>2}  {r[2]:<25s}  {r[3]}")

conn.close()
print("\nDone.")
