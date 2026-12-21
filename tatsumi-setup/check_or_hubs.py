import geopandas as gpd
from shapely.geometry import Point
from collections import defaultdict
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Read OR lines
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\Okami City Netwrok.gpkg'
or_lines = gpd.read_file(or_path, layer='Okami City Netwrok')

# Read existing OR stations
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations.gpkg'
stations = gpd.read_file(stations_path, layer='OR Stations')

okami_chuo = Point(158.2398, -16.7422)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

# 1. Find all OR line endpoints (terminus stations)
print("=== OR LINE ENDPOINTS ===\n")
endpoints = []
for idx, row in or_lines.iterrows():
    name = str(row.get('Line Name', '')).strip()
    geom = row.geometry
    if geom and geom.geom_type == 'LineString':
        coords = list(geom.coords)
        start = Point(coords[0])
        end = Point(coords[-1])
        is_loop = coords[0][0] == coords[-1][0] and coords[0][1] == coords[-1][1]
        d_start = dist_km(start, okami_chuo)
        d_end = dist_km(end, okami_chuo)
        endpoints.append((name, 'start', start, d_start))
        if not is_loop:
            endpoints.append((name, 'end', end, d_end))
        print(f"  {name:40s}  start=({start.x:.4f},{start.y:.4f}) d={d_start:.1f}km  end=({end.x:.4f},{end.y:.4f}) d={d_end:.1f}km  {'LOOP' if is_loop else ''}")

# 2. Find OR-to-OR interchanges: where different OR lines come within 1km of each other
print("\n=== OR-TO-OR INTERCHANGES (lines within 1km of each other) ===\n")

HUB_THRESHOLD_KM = 1.0

# Check all pairs of OR lines for proximity
for i in range(len(or_lines)):
    for j in range(i+1, len(or_lines)):
        row1 = or_lines.iloc[i]
        row2 = or_lines.iloc[j]
        name1 = str(row1.get('Line Name', '')).strip()
        name2 = str(row2.get('Line Name', '')).strip()
        geom1 = row1.geometry
        geom2 = row2.geometry
        if geom1 is None or geom2 is None:
            continue
        
        # Find closest points between the two lines
        dist = geom1.distance(geom2)
        dist_km_val = dist * 108.5
        
        if dist_km_val < HUB_THRESHOLD_KM:
            # Find the actual nearest points
            from shapely.ops import nearest_points
            pt1, pt2 = nearest_points(geom1, geom2)
            mid_x = (pt1.x + pt2.x) / 2
            mid_y = (pt1.y + pt2.y) / 2
            mid = Point(mid_x, mid_y)
            d_chuo = dist_km(mid, okami_chuo)
            print(f"  {name1:40s} <-> {name2:40s}  dist={dist_km_val:.2f}km  at ({mid_x:.4f},{mid_y:.4f})  d_from_chuo={d_chuo:.1f}km")

# 3. Check OR station spacing — find stations that are too close (< 1km apart on same line)
print("\n=== STATIONS TOO CLOSE TOGETHER (< 1km on same line) ===\n")

line_groups = defaultdict(list)
for _, row in stations.iterrows():
    line_groups[str(row.get('line_name', '')).strip()].append(row)

for line_name, stns in line_groups.items():
    stns_sorted = sorted(stns, key=lambda r: int(r.get('sequence', 0)))
    for i in range(len(stns_sorted) - 1):
        s1 = stns_sorted[i]
        s2 = stns_sorted[i+1]
        d = dist_km(s1.geometry, s2.geometry)
        if d < 1.0:
            print(f"  {line_name:40s}  s{int(s1['sequence']):02d}->s{int(s2['sequence']):02d}  dist={d:.2f}km  ({s1.geometry.x:.4f},{s1.geometry.y:.4f}) -> ({s2.geometry.x:.4f},{s2.geometry.y:.4f})")

# 4. Find OR line terminus points that are near other OR line terminus points (convergence hubs)
print("\n=== TERMINUS CONVERGENCE HUBS ===\n")

for i in range(len(endpoints)):
    name1, role1, pt1, d1 = endpoints[i]
    for j in range(i+1, len(endpoints)):
        name2, role2, pt2, d2 = endpoints[j]
        if name1 == name2:
            continue
        d = dist_km(pt1, pt2)
        if d < 2.0:  # within 2km = convergence hub
            print(f"  {name1} ({role1}) <-> {name2} ({role2})  dist={d:.2f}km  at ({pt1.x:.4f},{pt1.y:.4f})  d_from_chuo={d1:.1f}km")
