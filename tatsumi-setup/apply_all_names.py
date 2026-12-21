import geopandas as gpd, sys, math, sqlite3, re
from shapely.geometry import LineString, Point
from shapely import wkb as wkb_mod
import struct

def point_to_wkb(pt):
    """Convert Point to WKB bytes"""
    wkb_byte_order = b'\x01'  # little endian
    wkb_type = struct.pack('<I', 1)  # Point = 1
    x = struct.pack('<d', pt.x)
    y = struct.pack('<d', pt.y)
    return wkb_byte_order + wkb_type + x + y
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
or_path = base + r'\OR Railways\OR Stations v5b.gpkg'
net_path = base + r'\OR Railways\Okami City Netwrok.gpkg'

# Load line geometries
net = gpd.read_file(net_path, layer='Okami City Netwrok')

# Get the two line geometries we need
fuku_line = None
nishi_fs_line = None
for _, r in net.iterrows():
    ln = r['Line Name'].strip()
    if ln == 'OR Fukushima Line':
        fuku_line = r.geometry
    if 'Fukushima - Shinagawa' in ln:
        nishi_fs_line = r.geometry

# Load OR stations
or_s = gpd.read_file(or_path, layer='OR Stations')

# Find Okami Chuo for distance calc
chuo_pt = None
for _, r in or_s.iterrows():
    if 'Okami Chuo' in str(r.get('name_en', '')):
        chuo_pt = r.geometry
        break

def dk(p1, p2):
    dx = (p1.x - p2.x) * 106.5
    dy = (p1.y - p2.y) * 111.0
    return math.sqrt(dx*dx + dy*dy)

# ========================================
# 1. NISHI-HARUJIMA MAIN LINE (FUKUSHIMA - SHINAGAWA)
# 24 stations along 182km line
# ========================================
nishi_fs_names = [
    ('Fukushima', '福島'), ('Nihonmatsu', '二本松'), ('Kunimi', '国見'),
    ('Shiroishi', '白石'), ('Ogawara', '大河原'), ('Funaoka', '船岡'),
    ('Shibata', '柴田'), ('Kurokawa', '黒川'), ('Tomiya', '富谷'),
    ('Rifu', '利府'), ('Matsushima', '松島'), ('Shiogama', '塩釜'),
    ('Tagajo', '多賀城'), ('Iwanuma', '岩沼'), ('Watari', '亘理'),
    ('Yamamoto', '山本'), ('Shichikashuku', '七ケ宿'), ('Marumori', '丸森'),
    ('Kakuda', '角田'), ('Tatsugo', '達吾'), ('Akune', '阿久根'),
    ('Amami', '奄美'), ('Yoron', '与論'), ('Shinagawa', '品川'),
]

nishi_fs_stations = []
for i, (name_en, name_jp) in enumerate(nishi_fs_names):
    frac = i / (len(nishi_fs_names) - 1)
    pt = nishi_fs_line.interpolate(frac, normalized=True)
    lat = pt.y
    if lat < -16.9:
        pref = 'Fukushima Prefecture'
        pref_iso = 'OK-04'
    else:
        pref = 'Miyagi Prefecture'
        pref_iso = 'OK-06'
    muni = name_en  # Use station name as municipality for now
    is_hub = 1 if name_en in ('Fukushima', 'Shinagawa') else 0
    dist = dk(pt, chuo_pt) if chuo_pt else 0
    nishi_fs_stations.append({
        'name_en': name_en, 'name_jp': name_jp, 'sequence': i + 1,
        'geom': pt, 'prefecture': pref, 'prefecture_iso': pref_iso,
        'municipality': muni, 'is_hub': is_hub, 'dist': dist,
        'line_name': 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)',
    })

print("Nishi-Harujima (Fukushima-Shinagawa): 24 stations placed")
for s in nishi_fs_stations:
    print(f"  seq={s['sequence']:>2}  {s['name_en']:<20s}  ({s['geom'].y:.4f}, {s['geom'].x:.4f})  {s['prefecture']}")

# ========================================
# 2. FUKUSHIMA LINE EXTENSION
# 5 new stations from Hana-saki to Natori
# ========================================
fuku_ext_names = [
    ('Shimotsuke', '下野'), ('Sukagawa', '須賀川'),
    ('Tanakura', '田倉'), ('Hanawa', '塙'), ('Natori', '名取'),
]

# Find Hana-saki position on the line
hana_saki = or_s[(or_s['line_name'] == 'OR Fukushima Line') & (or_s['name_en'] == 'Hana-saki')].iloc[0]
hana_pt = hana_saki.geometry
# Project Hana-saki onto the line
hana_proj = fuku_line.project(hana_pt)
line_total = fuku_line.length

# Place 5 stations between Hana-saki and line end
fuku_ext_stations = []
for i, (name_en, name_jp) in enumerate(fuku_ext_names):
    frac = (hana_proj + (i + 1) * (line_total - hana_proj) / len(fuku_ext_names)) / line_total
    frac = min(frac, 1.0)
    pt = fuku_line.interpolate(frac, normalized=True)
    dist = dk(pt, chuo_pt) if chuo_pt else 0
    seq = 24 + i  # After Hana-saki (seq 23)
    fuku_ext_stations.append({
        'name_en': name_en, 'name_jp': name_jp, 'sequence': seq,
        'geom': pt, 'prefecture': 'Fukushima Prefecture', 'prefecture_iso': 'OK-04',
        'municipality': name_en, 'is_hub': 1 if name_en == 'Natori' else 0,
        'dist': dist, 'line_name': 'OR Fukushima Line',
    })

print(f"\nFukushima Line extension: 5 stations placed")
for s in fuku_ext_stations:
    print(f"  seq={s['sequence']:>2}  {s['name_en']:<20s}  ({s['geom'].y:.4f}, {s['geom'].x:.4f})")

# ========================================
# 3. NISHI-HARUJIMA MAIN LINE (30 stations) - RENAME + REORDER
# ========================================
nishi30 = or_s[or_s['line_name'] == 'OR Nishi-Harujima Main Line'].copy()
nishi30 = nishi30.reset_index()  # index becomes 'index' column
# Use station_id to identify rows in the GeoPackage

renames = {
    'Kiku-hama': ('Samegawa', '寒川'),
    'Nanami-hama': ('Shiomi', '潮見'),
    'Aki-dori': ('Tatsuno', '辰野'),
    'Yui-no': ('Yuino', '湯井野'),
    'Wakaba-zato': ('Komaki', '小牧'),
    'Shinon-bashi': ('Nishio', '西尾'),
    'Hotaru-saki': ('Misaki', '三崎'),
    'Sora-zato': ('Otowa', '音羽'),
    'Yui-zato': ('Higashi-Okazaki', '東岡崎'),
    'Sora-bashi': ('Yahagigawa', '矢作川'),
    'Azumi-hama': ('Nishiura', '西浦'),
    'Nanami-bashi': ('Katahara', '形原'),
    'Aki-numa': ('Akinuma', '秋沼'),
    'Akira-hara': ('Kira', '吉良'),
}

# Sort by distance from Fukushima (the line start)
fuku_geom = nishi30[nishi30['name_en'] == 'Fukushima'].iloc[0].geometry
nishi30['dist_from_fuku'] = nishi30.geometry.apply(lambda g: dk(g, fuku_geom))
nishi30 = nishi30.sort_values('dist_from_fuku').reset_index(drop=True)

print(f"\nNishi-Harujima Main Line (30 stations) - reordered + renamed:")
for i, (_, r) in enumerate(nishi30.iterrows()):
    old = r['name_en']
    new = renames.get(old, (old, r.get('name_jp', '')))
    print(f"  new_seq={i+1:>2}  {old:<25s} -> {new[0]:<20s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# ========================================
# 4. WRITE TO GEOPACKAGE
# ========================================
print("\nWriting to GeoPackage...")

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

# Get max fid and station_id
cur.execute('SELECT MAX(fid) FROM "OR Stations"')
max_fid = cur.fetchone()[0]
cur.execute('SELECT MAX(station_id) FROM "OR Stations"')
max_sid = cur.fetchone()[0]

# Insert Nishi-Harujima (Fukushima-Shinagawa) stations (skip Fukushima, already exists)
new_fid = max_fid
new_sid = max_sid
for s in nishi_fs_stations:
    if s['name_en'] == 'Fukushima':
        continue  # Already exists
    new_fid += 1
    new_sid += 1
    geom_wkb = point_to_wkb(s['geom'])
    cur.execute(
        'INSERT INTO "OR Stations" (fid, geom, station_id, line_name, sequence, '
        'dist_from_chuo_km, is_hub, hub_info, metro_interchange, shinkansen_interchange, '
        'or_interchange, name_en, name_jp, municipality, prefecture, prefecture_iso) '
        'VALUES (?, ?, ?, ?, ?, ?, ?, "", "", "", "", ?, ?, ?, ?, ?)',
        (new_fid, geom_wkb, float(new_sid), s['line_name'], float(s['sequence']),
         s['dist'], s['is_hub'], s['name_en'], s['name_jp'],
         s['municipality'], s['prefecture'], s['prefecture_iso'])
    )
print(f"  Inserted {new_fid - max_fid} Nishi-Harujima (Fukushima-Shinagawa) stations")

# Insert Fukushima Line extension stations
for s in fuku_ext_stations:
    new_fid += 1
    new_sid += 1
    geom_wkb = point_to_wkb(s['geom'])
    cur.execute(
        'INSERT INTO "OR Stations" (fid, geom, station_id, line_name, sequence, '
        'dist_from_chuo_km, is_hub, hub_info, metro_interchange, shinkansen_interchange, '
        'or_interchange, name_en, name_jp, municipality, prefecture, prefecture_iso) '
        'VALUES (?, ?, ?, ?, ?, ?, ?, "", "", "", "", ?, ?, ?, ?, ?)',
        (new_fid, geom_wkb, float(new_sid), s['line_name'], float(s['sequence']),
         s['dist'], s['is_hub'], s['name_en'], s['name_jp'],
         s['municipality'], s['prefecture'], s['prefecture_iso'])
    )
print(f"  Inserted {len(fuku_ext_stations)} Fukushima Line extension stations")

# Rename and reorder Nishi-Harujima Main Line (30 stations)
for i, (_, r) in enumerate(nishi30.iterrows()):
    old_name = r['name_en']
    new_name, new_jp = renames.get(old_name, (old_name, r.get('name_jp', '')))
    cur.execute(
        'UPDATE "OR Stations" SET name_en = ?, name_jp = ?, sequence = ? WHERE station_id = ?',
        (new_name, new_jp, float(i + 1), float(r['station_id']))
    )
print(f"  Renamed and reordered 30 Nishi-Harujima Main Line stations")

# Recreate R-tree triggers
for t in rtree_triggers:
    if t in trigger_sqls:
        cur.execute(trigger_sqls[t])

# Update feature count
cur.execute("UPDATE gpkg_ogr_contents SET feature_count = (SELECT COUNT(*) FROM \"OR Stations\") WHERE lower(table_name) = lower('OR Stations')")

conn.commit()

# Verify
print("\n=== VERIFICATION ===")
cur.execute('SELECT COUNT(*) FROM "OR Stations"')
print(f"Total OR stations: {cur.fetchone()[0]}")

cur.execute("SELECT COUNT(*) FROM \"OR Stations\" WHERE line_name = 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)'")
print(f"Nishi-Harujima (Fukushima-Shinagawa): {cur.fetchone()[0]} stations")

cur.execute("SELECT sequence, name_en FROM \"OR Stations\" WHERE line_name = 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)' ORDER BY sequence")
for r in cur.fetchall():
    print(f"  seq={int(r[0]):>2}  {r[1]}")

cur.execute("SELECT sequence, name_en FROM \"OR Stations\" WHERE line_name = 'OR Fukushima Line' ORDER BY sequence")
print("\nFukushima Line:")
for r in cur.fetchall():
    print(f"  seq={int(r[0]):>2}  {r[1]}")

cur.execute("SELECT sequence, name_en FROM \"OR Stations\" WHERE line_name = 'OR Nishi-Harujima Main Line' ORDER BY sequence")
print("\nNishi-Harujima Main Line (30 stations):")
for r in cur.fetchall():
    print(f"  seq={int(r[0]):>2}  {r[1]}")

conn.close()
print("\nDone.")
