import sqlite3, json, sys
sys.stdout.reconfigure(encoding='utf-8')

gpkg_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
ward_json = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\ward_alloc.json'
layer_name = '00_OKAMI METRO STATIOND'

with open(ward_json, 'r', encoding='utf-8') as f:
    ward_data = json.load(f)

# Build lookups
ward_lookup = {}
name_ward = {}
for sid, s in ward_data.items():
    ward_lookup[str(sid)] = s['ward']
    name_ward[s['name_en']] = s['ward']

conn = sqlite3.connect(gpkg_path)
cur = conn.cursor()

# Check if ward column exists
cur.execute(f'PRAGMA table_info("{layer_name}")')
cols = [c[1] for c in cur.fetchall()]
print(f"Columns: {cols}")

if 'ward' not in cols:
    cur.execute(f'ALTER TABLE "{layer_name}" ADD COLUMN ward TEXT DEFAULT \'\'')
    conn.commit()
    print("Added 'ward' column")
else:
    print("'ward' column already exists")

# Get all stations
cur.execute(f'SELECT station_id, name_en FROM "{layer_name}"')
rows = cur.fetchall()

# Drop spatial triggers temporarily to avoid ST_IsEmpty errors
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger'")
triggers = cur.fetchall()
for tname, tsql in triggers:
    cur.execute(f'DROP TRIGGER IF EXISTS "{tname}"')
    print(f"Dropped trigger: {tname}")

# Update ward values
updated = 0
unmatched = []
for station_id, name_en in rows:
    sid_str = str(station_id) if station_id is not None else ''
    ward = ward_lookup.get(sid_str, '')
    if not ward and name_en:
        ward = name_ward.get(name_en, '')
    if ward:
        cur.execute(f'UPDATE "{layer_name}" SET ward = ? WHERE station_id = ?', (ward, station_id))
        updated += 1
    else:
        unmatched.append((station_id, name_en))

# Normalize line_code
cur.execute(f'UPDATE "{layer_name}" SET line_code = TRIM(CAST(line_code AS TEXT))')
cur.execute(f'UPDATE "{layer_name}" SET line_code = \'I\' WHERE line_code = \'Ⅰ\'')

conn.commit()
print(f"\nUpdated {updated} stations with ward values")
if unmatched:
    print(f"Unmatched ({len(unmatched)}):")
    for sid, name in unmatched:
        print(f"  {sid}\t{name}")

# Verify
cur.execute(f'SELECT ward, COUNT(*) FROM "{layer_name}" GROUP BY ward ORDER BY COUNT(*) DESC')
print("\nWard distribution:")
for ward, count in cur.fetchall():
    print(f"  {ward}: {count}")

# Recreate triggers
for tname, tsql in triggers:
    if tsql:
        cur.execute(tsql)
        print(f"Recreated trigger: {tname}")

conn.commit()
conn.close()
print(f"\nDone. GeoPackage updated: {gpkg_path}")
