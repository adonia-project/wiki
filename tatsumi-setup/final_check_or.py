import geopandas as gpd
from shapely.geometry import Point
from shapely.ops import nearest_points
from collections import defaultdict
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Read OR stations v3
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v3.gpkg'
stations = gpd.read_file(stations_path, layer='OR Stations')

# Read OR lines
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\Okami City Netwrok.gpkg'
or_lines = gpd.read_file(or_path, layer='Okami City Netwrok')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

okami_chuo = Point(158.2398, -16.7422)

# ============================================================
# CHECK 1: Station spacing on same line (consecutive stations)
# ============================================================
print("=== CHECK 1: STATION SPACING (consecutive on same line) ===\n")
print(f"{'Line':40s} {'Seq':>4s} {'Seq':>4s} {'Dist':>7s} {'d_chuo':>7s}  {'Flag'}")
print("-" * 80)

spacing_issues = []
line_groups = defaultdict(list)
for _, row in stations.iterrows():
    line_groups[str(row.get('line_name', '')).strip()].append(row)

for line_name in sorted(line_groups.keys()):
    stns = sorted(line_groups[line_name], key=lambda r: int(r.get('sequence', 0)))
    for i in range(len(stns) - 1):
        s1 = stns[i]
        s2 = stns[i+1]
        d = dist_km(s1.geometry, s2.geometry)
        d_chuo = dist_km(s2.geometry, okami_chuo)
        
        # Flag issues
        flag = ''
        if d < 1.0:
            flag = '*** TOO CLOSE (< 1km)'
            spacing_issues.append((line_name, int(s1['sequence']), int(s2['sequence']), d, d_chuo, 'TOO CLOSE'))
        elif d < 1.5:
            flag = '* CLOSE (< 1.5km)'
            spacing_issues.append((line_name, int(s1['sequence']), int(s2['sequence']), d, d_chuo, 'CLOSE'))
        elif d > 15:
            flag = '*** TOO FAR (> 15km)'
            spacing_issues.append((line_name, int(s1['sequence']), int(s2['sequence']), d, d_chuo, 'TOO FAR'))
        
        if flag:
            print(f"  {line_name:40s} {int(s1['sequence']):4d} {int(s2['sequence']):4d} {d:6.2f}km {d_chuo:6.1f}km  {flag}")

if not spacing_issues:
    print("  All station spacing OK (1.5-15km)")
else:
    print(f"\n  {len(spacing_issues)} spacing issues found")

# ============================================================
# CHECK 2: Same station on different lines (cross-line duplicates)
# Stations within 500m of each other on different lines = same station
# ============================================================
print("\n\n=== CHECK 2: CROSS-LINE STATIONS AT SAME LOCATION (within 500m) ===\n")
print("These are interchange stations where multiple OR lines stop at the same place.\n")

all_stations = list(stations.iterrows())
cross_line_matches = []

for i in range(len(all_stations)):
    idx1, s1 = all_stations[i]
    name1 = str(s1.get('line_name', '')).strip()
    seq1 = int(s1.get('sequence', 0))
    pt1 = s1.geometry
    
    for j in range(i+1, len(all_stations)):
        idx2, s2 = all_stations[j]
        name2 = str(s2.get('line_name', '')).strip()
        seq2 = int(s2.get('sequence', 0))
        pt2 = s2.geometry
        
        if name1 == name2:
            continue  # same line, skip
        
        d = dist_km(pt1, pt2)
        if d < 0.5:  # within 500m = same station
            cross_line_matches.append((name1, seq1, name2, seq2, d, 
                                      (pt1.x + pt2.x)/2, (pt1.y + pt2.y)/2,
                                      dist_km(pt1, okami_chuo)))

print(f"{'Line 1':40s} {'Seq':>4s}  {'Line 2':40s} {'Seq':>4s}  {'Dist':>6s}  {'d_chuo':>7s}")
print("-" * 120)
for name1, seq1, name2, seq2, d, mx, my, d_chuo in sorted(cross_line_matches, key=lambda x: x[4]):
    print(f"  {name1:40s} {seq1:4d}  {name2:40s} {seq2:4d}  {d:5.3f}km  {d_chuo:6.1f}km")

print(f"\n  Total cross-line shared stations: {len(cross_line_matches)}")

# ============================================================
# CHECK 3: Check if the or_interchange field matches actual cross-line proximity
# ============================================================
print("\n\n=== CHECK 3: OR INTERCHANGE FIELD vs ACTUAL PROXIMITY ===\n")
print("Checking if stations tagged as OR interchanges actually have another OR line nearby.\n")

mismatch_count = 0
for _, row in stations.iterrows():
    pt = row.geometry
    line_name = str(row.get('line_name', '')).strip()
    or_ic = str(row.get('or_interchange', '')).strip()
    
    # Find actual nearby OR stations on different lines
    nearby = []
    for _, s2 in stations.iterrows():
        name2 = str(s2.get('line_name', '')).strip()
        if name2 == line_name:
            continue
        if dist_km(pt, s2.geometry) < 0.5:
            nearby.append(name2)
    
    has_or_ic = bool(or_ic)
    has_nearby = len(nearby) > 0
    
    if has_or_ic and not has_nearby:
        mismatch_count += 1
        if mismatch_count <= 10:
            print(f"  FALSE POSITIVE: {line_name} s{int(row['sequence']):02d} has or_interchange='{or_ic}' but no nearby OR station")
    elif not has_or_ic and has_nearby:
        mismatch_count += 1
        if mismatch_count <= 10:
            print(f"  MISSING: {line_name} s{int(row['sequence']):02d} has nearby {nearby} but no or_interchange field")

if mismatch_count == 0:
    print("  All OR interchange fields match actual proximity")
else:
    print(f"\n  {mismatch_count} mismatches found")

# ============================================================
# CHECK 4: Stations that are on the wrong line (not snapped to nearest)
# ============================================================
print("\n\n=== CHECK 4: STATIONS FAR FROM THEIR OWN LINE ===\n")

line_geoms = defaultdict(list)
for _, row in or_lines.iterrows():
    name = str(row.get('Line Name', '')).strip()
    geom = row.geometry
    if geom and geom.geom_type == 'LineString':
        line_geoms[name].append(geom)

far_count = 0
for _, row in stations.iterrows():
    pt = row.geometry
    line_name = str(row.get('line_name', '')).strip()
    own_geoms = line_geoms.get(line_name, [])
    
    min_d = float('inf')
    for geom in own_geoms:
        if geom:
            np = nearest_points(pt, geom)[1]
            d = dist_km(pt, np)
            if d < min_d:
                min_d = d
    
    if min_d > 0.1:  # more than 100m from line
        far_count += 1
        print(f"  {line_name:40s} s{int(row['sequence']):02d}  ({pt.x:.4f},{pt.y:.4f})  d={min_d:.3f}km")

if far_count == 0:
    print("  All stations are on their line geometry (< 100m)")
else:
    print(f"\n  {far_count} stations far from their line")

# ============================================================
# SUMMARY
# ============================================================
print("\n\n=== SUMMARY ===")
print(f"  Total stations: {len(stations)}")
print(f"  Spacing issues: {len(spacing_issues)}")
print(f"  Cross-line shared stations: {len(cross_line_matches)}")
print(f"  OR interchange field mismatches: {mismatch_count}")
print(f"  Stations far from line: {far_count}")
