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

# Check: which municipalities are near private stations but NOT used in any name?
print("=== MUNICIPALITIES NEAR PRIVATE STATIONS ===\n")

from collections import defaultdict

# For each non-hub private station, find nearest municipality
mun_usage = defaultdict(list)  # mun -> list of (line, seq, current_name, dist)
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    min_d = 999
    nearest_mun = ''
    for _, orow in or_stations.iterrows():
        d = dist_km(pt, orow.geometry)
        if d < min_d:
            min_d = d
            nearest_mun = str(orow.get('municipality', '')).strip()
    
    if min_d < 3 and nearest_mun and nearest_mun != 'Okami':
        mun_usage[nearest_mun].append((line, seq, name, min_d))

# Print municipalities and their nearby stations
for mun in sorted(mun_usage.keys()):
    entries = mun_usage[mun]
    print(f"\n  {mun} ({len(entries)} stations nearby):")
    for line, seq, name, d in entries:
        has_mun = mun.lower() in name.lower() or mun.replace('-', '').lower() in name.lower().replace('-', '')
        status = "OK" if has_mun else "*** MISSING ***"
        print(f"    {line:45s} s{seq:02d}  {name:25s}  d={d:.1f}km  {status}")
