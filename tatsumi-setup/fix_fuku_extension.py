import geopandas as gpd, sqlite3, sys, math, struct
from shapely import wkb as wkb_mod
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
or_path = base + r'\OR Railways\OR Stations v5b.gpkg'
net_path = base + r'\OR Railways\Okami City Netwrok.gpkg'

# Load line geometry
net = gpd.read_file(net_path, layer='Okami City Netwrok')
fuku_line = None
for _, r in net.iterrows():
    if r['Line Name'].strip() == 'OR Fukushima Line':
        fuku_line = r.geometry
        break

# Load stations
or_s = gpd.read_file(or_path, layer='OR Stations')
chuo_pt = or_s[or_s['name_en'] == 'Okami Chuo'].iloc[1].geometry if len(or_s[or_s['name_en'] == 'Okami Chuo']) > 1 else or_s[or_s['name_en'] == 'Okami Chuo'].iloc[0].geometry

def dk(p1, p2):
    dx = (p1.x - p2.x) * 106.5
    dy = (p1.y - p2.y) * 111.0
    return math.sqrt(dx*dx + dy*dy)

hana_saki = or_s[(or_s['line_name'] == 'OR Fukushima Line') & (or_s['name_en'] == 'Hana-saki')].iloc[0]
hana_pt = hana_saki.geometry

# Project Hana-saki onto line
hana_proj = fuku_line.project(hana_pt)
line_total = fuku_line.length
print(f"Line total length: {line_total:.4f} degrees")
print(f"Hana-saki projection: {hana_proj:.4f} degrees ({hana_proj/line_total:.2%} from start)")
print(f"Line start (south/Natori): ({fuku_line.coords[0][1]:.4f}, {fuku_line.coords[0][0]:.4f})")
print(f"Line end (north/Yanagimoto): ({fuku_line.coords[-1][1]:.4f}, {fuku_line.coords[-1][0]:.4f})")

# Place 5 stations between Hana-saki and the SOUTH end (start of line)
# The start of the line is the south end where Natori should be
ext_names = [
    ('Shimotsuke', '下野'), ('Sukagawa', '須賀川'),
    ('Tanakura', '田倉'), ('Hanawa', '塙'), ('Natori', '名取'),
]

new_stations = []
for i, (name_en, name_jp) in enumerate(ext_names):
    # Distance from Hana-saki toward start of line
    frac = (hana_proj - (i + 1) * hana_proj / len(ext_names)) / line_total
    frac = max(frac, 0.0)
    pt = fuku_line.interpolate(frac, normalized=True)
    dist = dk(pt, chuo_pt)
    seq = 24 + i
    new_stations.append({
        'name_en': name_en, 'name_jp': name_jp, 'sequence': seq,
        'geom': pt, 'prefecture': 'Fukushima Prefecture', 'prefecture_iso': 'OK-04',
        'municipality': name_en, 'is_hub': 1 if name_en == 'Natori' else 0,
        'dist': dist,
    })

print("\nNew Fukushima Line extension stations (south from Hana-saki):")
for s in new_stations:
    print(f"  seq={s['sequence']:>2}  {s['name_en']:<20s}  ({s['geom'].y:.4f}, {s['geom'].x:.4f})")

# Write to GeoPackage
conn = sqlite3.connect(or_path)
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

# Delete wrong extension stations (fids 310-314)
cur.execute('DELETE FROM "OR Stations" WHERE fid >= 310 AND fid <= 314')
deleted = cur.connection.total_changes
print(f"\nDeleted {deleted} wrong extension stations")

# Get max fid and station_id
cur.execute('SELECT MAX(fid) FROM "OR Stations"')
max_fid = cur.fetchone()[0]
cur.execute('SELECT MAX(station_id) FROM "OR Stations"')
max_sid = cur.fetchone()[0]

# Insert correct extension stations
new_fid = max_fid
new_sid = max_sid
for s in new_stations:
    new_fid += 1
    new_sid += 1
    wkb_bytes = wkb_mod.dumps(s['geom'])
    gpkg_header = b'GP' + struct.pack('>H', 1) + struct.pack('<I', 4326)
    geom = gpkg_header + wkb_bytes
    cur.execute(
        'INSERT INTO "OR Stations" (fid, geom, station_id, line_name, sequence, '
        'dist_from_chuo_km, is_hub, hub_info, metro_interchange, shinkansen_interchange, '
        'or_interchange, name_en, name_jp, municipality, prefecture, prefecture_iso) '
        'VALUES (?, ?, ?, "OR Fukushima Line", ?, ?, ?, "", "", "", "", ?, ?, ?, ?, ?)',
        (new_fid, geom, float(new_sid), float(s['sequence']),
         s['dist'], s['is_hub'], s['name_en'], s['name_jp'],
         s['municipality'], s['prefecture'], s['prefecture_iso'])
    )
print(f"Inserted {len(new_stations)} correct extension stations")

# Recreate triggers
for t in rtree_triggers:
    if t in trigger_sqls:
        cur.execute(trigger_sqls[t])

# Update feature count
cur.execute("UPDATE gpkg_ogr_contents SET feature_count = (SELECT COUNT(*) FROM \"OR Stations\") WHERE lower(table_name) = lower('OR Stations')")

conn.commit()

# Verify
cur.execute('SELECT COUNT(*) FROM "OR Stations"')
print(f"\nTotal OR stations: {cur.fetchone()[0]}")
cur.execute('SELECT sequence, name_en FROM "OR Stations" WHERE line_name = "OR Fukushima Line" ORDER BY sequence')
print("\nFukushima Line:")
for r in cur.fetchall():
    print(f"  seq={int(r[0]):>2}  {r[1]}")

conn.close()
print("Done.")
