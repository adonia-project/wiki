import sqlite3, json, sys
sys.stdout.reconfigure(encoding='utf-8')

gpkg_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
ward_json = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\ward_alloc.json'

# Load ward data
with open(ward_json, 'r', encoding='utf-8') as f:
    ward_data = json.load(f)

# Connect to GeoPackage as SQLite
conn = sqlite3.connect(gpkg_path)
cur = conn.cursor()

# Check existing columns
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print(f"Tables in GeoPackage: {tables}")

# Find the main feature table (not gpkg_* metadata tables)
feature_tables = [t for t in tables if not t.startswith('gpkg_') and t != 'sqlite_sequence' and t != 'layer_styles']
print(f"Feature tables: {feature_tables}")

# Use the first feature table (the main one, not rtree)
layer_name = None
for t in feature_tables:
    if not t.startswith('rtree_'):
        layer_name = t
        break
print(f"Using layer: {layer_name}")

# Check current columns
cur.execute(f'PRAGMA table_info("{layer_name}")')
cols = cur.fetchall()
col_names = [c[1] for c in cols]
print(f"Columns: {col_names}")

# Add ward column if it doesn't exist
if 'ward' not in col_names:
    cur.execute(f'ALTER TABLE "{layer_name}" ADD COLUMN ward TEXT DEFAULT \'\'')
    print("Added 'ward' column")
else:
    print("'ward' column already exists, updating values")

# Build lookup: station_id -> ward
ward_lookup = {}
for sid, s in ward_data.items():
    ward_lookup[str(sid)] = s['ward']

# Also build name-based lookup
name_ward = {}
for sid, s in ward_data.items():
    name_ward[s['name_en']] = s['ward']

# Update ward values
updated = 0
unmatched = []

# Get all stations
cur.execute(f'SELECT station_id, name_en FROM "{layer_name}"')
rows = cur.fetchall()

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

conn.commit()
print(f"\nUpdated {updated} stations with ward values")

if unmatched:
    print(f"Unmatched ({len(unmatched)}):")
    for sid, name in unmatched:
        print(f"  {sid}\t{name}")

# Also normalize line_code: strip whitespace, convert Ⅰ to I
cur.execute(f'UPDATE "{layer_name}" SET line_code = TRIM(line_code)')
cur.execute(f'UPDATE "{layer_name}" SET line_code = \'I\' WHERE line_code = \'Ⅰ\'')
conn.commit()
print("Normalized line_code (stripped whitespace, Ⅰ→I)")

# Verify
cur.execute(f'SELECT ward, COUNT(*) FROM "{layer_name}" GROUP BY ward ORDER BY COUNT(*) DESC')
print("\nWard distribution:")
for ward, count in cur.fetchall():
    print(f"  {ward}: {count}")

conn.close()
print(f"\nDone. GeoPackage updated: {gpkg_path}")
