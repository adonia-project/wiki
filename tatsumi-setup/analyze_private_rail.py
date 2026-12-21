import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# Load OR stations
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

# Load Metro stations
metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_stations = gpd.read_file(metro_path)

# Load wards
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)

# Load Shinkansen stations
sk_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Harujima Shinkansen Stations Snapped.gpkg'
sk_stations = gpd.read_file(sk_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Get all OR station prefectures and municipalities
print("=== OR STATION PREFECTURES ===\n")
prefectures = set()
for _, row in or_stations.iterrows():
    pref = str(row.get('prefecture', '')).strip()
    if pref and pref != 'nan':
        prefectures.add(pref)
for p in sorted(prefectures):
    print(f"  {p}")

# Show all OR line terminus stations (start and end of each line)
print("\n=== OR LINE TERMINUS STATIONS ===\n")
from collections import defaultdict
line_stations = defaultdict(list)
for _, row in or_stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    mun = str(row.get('municipality', '')).strip()
    pref = str(row.get('prefecture', '')).strip()
    pt = row.geometry
    line_stations[line].append((seq, name, mun, pref, pt))

for line in sorted(line_stations.keys()):
    stations = sorted(line_stations[line])
    if len(stations) < 2:
        continue
    first = stations[0]
    last = stations[-1]
    print(f"  {line}")
    print(f"    Start: s{first[0]:02d} {first[1]:25s}  {first[2]:20s}  {first[3]:25s}  ({first[4].x:.4f}, {first[4].y:.4f})")
    print(f"    End:   s{last[0]:02d} {last[1]:25s}  {last[2]:20s}  {last[3]:25s}  ({last[4].x:.4f}, {last[4].y:.4f})")
    print()

# Show Shinkansen stations for context
print("=== SHINKANSEN STATIONS ===\n")
for _, row in sk_stations.iterrows():
    name = str(row.get('Name', '')).strip()
    pt = row.geometry
    print(f"  {name:25s}  ({pt.x:.4f}, {pt.y:.4f})")

# Show all wards with their centroids and sizes
print("\n=== OKAMI WARDS ===\n")
for _, wrow in wards.iterrows():
    ward = str(wrow.get('ward', '')).strip()
    geom = wrow.geometry
    cx, cy = geom.centroid.x, geom.centroid.y
    area = geom.area * 106.5 * 111.0  # rough km2
    print(f"  {ward:20s}  centroid: ({cx:.4f}, {cy:.4f})  area: ~{area:.0f} km²")

# Coverage analysis: for each ward, what OR and Metro stations are inside or near?
print("\n=== WARD COVERAGE ANALYSIS ===\n")
all_stations = []
for _, row in or_stations.iterrows():
    all_stations.append(('OR', str(row.get('name_en', '')).strip(), str(row.get('line_name', '')).strip(), row.geometry))
for _, row in metro_stations.iterrows():
    name = str(row.get('Name', '')).strip()
    line = str(row.get('Line', '')).strip()
    all_stations.append(('Metro', name, line, row.geometry))

for _, wrow in wards.iterrows():
    ward = str(wrow.get('ward', '')).strip()
    geom = wrow.geometry
    cx, cy = geom.centroid.x, geom.centroid.y
    
    # Stations inside ward
    inside = []
    for stype, sname, sline, spt in all_stations:
        if geom.contains(spt):
            inside.append((stype, sname, sline))
    
    # Nearest station if none inside
    if not inside:
        min_d = 999
        nearest = None
        for stype, sname, sline, spt in all_stations:
            d = dist_km(spt, type(spt)(cx, cy))
            if d < min_d:
                min_d = d
                nearest = (stype, sname, sline, d)
        print(f"  {ward:20s}  NO STATIONS INSIDE  nearest: {nearest[1]} ({nearest[0]}) {min_d:.1f}km")
    else:
        or_count = sum(1 for s in inside if s[0] == 'OR')
        metro_count = sum(1 for s in inside if s[0] == 'Metro')
        print(f"  {ward:20s}  OR: {or_count}  Metro: {metro_count}  Total: {len(inside)}")

# Now check prefecture geography — where are the prefectures relative to Okami?
print("\n=== PREFECTURE GEOGRAPHY (from OR station data) ===\n")
pref_stations = defaultdict(list)
for _, row in or_stations.iterrows():
    pref = str(row.get('prefecture', '')).strip()
    mun = str(row.get('municipality', '')).strip()
    pt = row.geometry
    pref_stations[pref].append((mun, pt))

for pref in sorted(pref_stations.keys()):
    stations = pref_stations[pref]
    xs = [p[1].x for p in stations]
    ys = [p[1].y for p in stations]
    cx = sum(xs) / len(xs)
    cy = sum(ys) / len(ys)
    municipalities = set(p[0] for p in stations)
    print(f"  {pref:25s}  stations: {len(stations):3d}  centroid: ({cx:.4f}, {cy:.4f})")
    print(f"    Municipalities: {sorted(municipalities)}")
    print()

# Check: which prefectures are adjacent to Okami Metropolis?
print("=== PREFECTURES ADJACENT TO OKAMI METROPOLIS ===\n")
okami_stations = pref_stations.get('Okami Metropolis', [])
if okami_stations:
    okami_xs = [p[1].x for p in okami_stations]
    okami_ys = [p[1].y for p in okami_stations]
    okami_cx = sum(okami_xs) / len(okami_xs)
    okami_cy = sum(okami_ys) / len(okami_ys)
    print(f"  Okami Metropolis centroid: ({okami_cx:.4f}, {okami_cy:.4f})")
    
    for pref in sorted(pref_stations.keys()):
        if pref == 'Okami Metropolis':
            continue
        stations = pref_stations[pref]
        pref_cx = sum(p[1].x for p in stations) / len(stations)
        pref_cy = sum(p[1].y for p in stations) / len(stations)
        d = dist_km(type(okami_stations[0][1])(okami_cx, okami_cy), type(stations[0][1])(pref_cx, pref_cy))
        # Direction from Okami
        dx = pref_cx - okami_cx
        dy = pref_cy - okami_cy
        if abs(dx) > abs(dy):
            direction = 'East' if dx > 0 else 'West'
        else:
            direction = 'North' if dy > 0 else 'South'
        print(f"  {pref:25s}  distance: {d:.0f}km  direction: {direction}")
