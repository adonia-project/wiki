import geopandas as gpd
import sys
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

print("=== CHECKING FOR ORPHANED STATIONS ===")
print("(Stations that are far from their assigned line)\n")

threshold = 0.005  # 500m from line

orphans = []
for idx, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    name = str(row.get('name_en', '')).strip()
    sid = str(row.get('station_id', '')).strip()
    ward = str(row.get('ward', '')).strip()
    pt = row.geometry
    
    # Find the line geometry
    line_row = lines[lines['letter code'].astype(str).str.strip() == lc]
    if len(line_row) == 0:
        orphans.append((idx, sid, name, lc, ward, -1, pt))
        continue
    
    line_geom = line_row.iloc[0].geometry
    dist = pt.distance(line_geom) * 111000  # meters
    
    if dist > threshold:
        orphans.append((idx, sid, name, lc, ward, dist, pt))

print(f"Found {len(orphans)} orphaned stations:\n")
for idx, sid, name, lc, ward, dist, pt in orphans:
    lat = pt.y
    lon = pt.x
    if dist < 0:
        print(f"  {sid:6s}  {name:45s}  line={lc}  ward={ward:15s}  ({lat:.5f}, {lon:.5f})  LINE DOESN'T EXIST")
    else:
        print(f"  {sid:6s}  {name:45s}  line={lc}  ward={ward:15s}  ({lat:.5f}, {lon:.5f})  {dist:.0f}m from line")

# Also check: what line are they actually closest to?
print("\n=== NEAREST LINE FOR EACH ORPHAN ===")
for idx, sid, name, lc, ward, dist, pt in orphans:
    best_line = None
    best_dist = 999
    for _, lrow in lines.iterrows():
        d = pt.distance(lrow.geometry) * 111000
        if d < best_dist:
            best_dist = d
            best_line = str(lrow['letter code']).strip()
    
    if dist < 0:
        print(f"  {sid} {name}: assigned={lc}, nearest={best_line} ({best_dist:.0f}m)")
    else:
        print(f"  {sid} {name}: assigned={lc} ({dist:.0f}m), nearest={best_line} ({best_dist:.0f}m)")
