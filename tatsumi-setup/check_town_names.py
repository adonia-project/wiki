import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Get all unique municipalities and their centroid
from collections import defaultdict
mun_pts = defaultdict(list)
for _, row in or_stations.iterrows():
    mun = str(row.get('municipality', '')).strip()
    if mun and mun != 'Okami':
        mun_pts[mun].append(row.geometry)

print("=== ALL MUNICIPALITIES ===\n")
for mun in sorted(mun_pts.keys()):
    pts = mun_pts[mun]
    avg_x = sum(p.x for p in pts) / len(pts)
    avg_y = sum(p.y for p in pts) / len(pts)
    print(f"  {mun:20s}  ({len(pts)} OR stations)  centroid=({avg_x:.4f}, {avg_y:.4f})")

# For each private station, find nearest municipality centroid
print("\n=== PRIVATE STATIONS AND NEAREST MUNICIPALITY ===\n")

missing = []
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    # Find nearest municipality centroid
    min_d = 999
    nearest_mun = ''
    for mun, pts in mun_pts.items():
        avg_x = sum(p.x for p in pts) / len(pts)
        avg_y = sum(p.y for p in pts) / len(pts)
        d = dist_km(pt, type(pts[0])(avg_x, avg_y))
        if d < min_d:
            min_d = d
            nearest_mun = mun
    
    has_mun = nearest_mun.lower() in name.lower() or nearest_mun.replace('-', '').lower() in name.lower().replace('-', '')
    
    if min_d < 5 and not has_mun:
        missing.append((line, seq, name, nearest_mun, min_d))

if missing:
    print(f"  STATIONS MISSING MUNICIPALITY NAME ({len(missing)}):")
    for line, seq, name, mun, d in missing:
        print(f"    {line:45s} s{seq:02d}  {name:25s}  nearest={mun} ({d:.1f}km)")
else:
    print("  All stations near municipalities have the municipality name.")

# Also check: which municipalities have NO private station named after them?
print("\n=== MUNICIPALITIES WITH NO PRIVATE STATION ===\n")
all_private_names = set(str(r.get('name_en', '')).strip().lower() for _, r in stations.iterrows())
for mun in sorted(mun_pts.keys()):
    mun_lower = mun.lower()
    found = any(mun_lower in n for n in all_private_names)
    if not found:
        print(f"  {mun} — no private station references this municipality")
