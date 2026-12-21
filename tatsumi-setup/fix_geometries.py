import sqlite3, sys, struct
from shapely import wkb as wkb_mod
sys.stdout.reconfigure(encoding='utf-8')

db = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'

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

# Get all new station fids (fids > 286)
cur.execute('SELECT fid, geom FROM "OR Stations" WHERE fid > 286')
rows = cur.fetchall()
print(f"Fixing {len(rows)} new station geometries")

for fid, geom in rows:
    # Strip the wrong 6-byte header I wrote earlier, keep the 21-byte WKB
    wkb_bytes = geom[6:]
    pt = wkb_mod.loads(wkb_bytes)
    # Create correct GeoPackage header + WKB
    # Header: "GP" + version (0x0001 big-endian uint16) + SRID (4326 little-endian uint32)
    wkb_bytes = wkb_mod.dumps(pt)
    gpkg_header = b'GP' + struct.pack('>H', 1) + struct.pack('<I', 4326)
    new_geom = gpkg_header + wkb_bytes
    cur.execute('UPDATE "OR Stations" SET geom = ? WHERE fid = ?', (new_geom, fid))
    print(f"  fid={fid} -> ({pt.y:.4f}, {pt.x:.4f})")

# Recreate triggers
for t in rtree_triggers:
    if t in trigger_sqls:
        cur.execute(trigger_sqls[t])

conn.commit()

# Verify with geopandas
import geopandas as gpd
gdf = gpd.read_file(db, layer='OR Stations')
new = gdf[gdf['line_name'] == 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)']
print(f"\nVerification: {len(new)} stations, all have geometry: {new.geometry.notna().all()}")
print(f"Sample: {new.iloc[0].geometry}")

conn.close()
print("Done.")
