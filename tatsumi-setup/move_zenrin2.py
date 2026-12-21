import geopandas as gpd
import sys
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
rivers_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\RIVERS NOT STALE.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
rivers = gpd.read_file(rivers_path)
lines = gpd.read_file(lines_path)

print(f"Stations CRS: {stations.crs}")
print(f"Rivers CRS: {rivers.crs}")
print(f"Lines CRS: {lines.crs}")

# Reproject rivers to match stations if needed
if stations.crs != rivers.crs:
    print(f"  Reprojecting rivers from {rivers.crs} to {stations.crs}")
    rivers = rivers.to_crs(stations.crs)

s_geom = lines[lines['letter code'].astype(str).str.strip() == 'S'].iloc[0].geometry
coords = list(s_geom.coords)
total_length = s_geom.length

# Zenrin current position (after the bad move)
zenrin = stations[stations['name_en'].str.strip() == 'Zenrin'].iloc[0]
print(f"\n=== ZENRIN CURRENT POSITION ===")
print(f"  Coords: ({zenrin.geometry.y:.5f}, {zenrin.geometry.x:.5f})")

# Check distance to nearest river
print(f"\n=== RIVER DISTANCE CHECK ===")
min_dist = float('inf')
nearest_river_idx = None
for i, rrow in rivers.iterrows():
    if rrow.geometry is None:
        continue
    d = zenrin.geometry.distance(rrow.geometry)
    if d < min_dist:
        min_dist = d
        nearest_river_idx = i

print(f"  Distance to nearest river: {min_dist * 111000:.0f}m")

# Check if S line crosses any rivers
print(f"\n=== S LINE / RIVER INTERSECTIONS ===")
for i, rrow in rivers.iterrows():
    if rrow.geometry is None:
        continue
    if s_geom.intersects(rrow.geometry):
        intersection = s_geom.intersection(rrow.geometry)
        if intersection.is_empty:
            continue
        if hasattr(intersection, 'geoms'):
            for geom in intersection.geoms:
                print(f"  River {i}: crosses at ({geom.y:.5f}, {geom.x:.5f})")
        elif hasattr(intersection, 'x'):
            print(f"  River {i}: crosses at ({intersection.y:.5f}, {intersection.x:.5f})")

# Get surrounding stations
s_stations = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
s20 = s_stations[s_stations['sequence'] == 20].iloc[0]  # Byakudou-cho (S)
s21 = s_stations[s_stations['sequence'] == 21].iloc[0]  # Zenrin
s22 = s_stations[s_stations['sequence'] == 22].iloc[0]  # Nakamori

print(f"\n=== CONTEXT ===")
print(f"  S20 Byakudou-cho (S): ({s20.geometry.y:.5f}, {s20.geometry.x:.5f})")
print(f"  S21 Zenrin:           ({s21.geometry.y:.5f}, {s21.geometry.x:.5f})")
print(f"  S22 Nakamori:         ({s22.geometry.y:.5f}, {s22.geometry.x:.5f})")

# Find the best position — scan along S line between S20 and S22
# Find position furthest from all rivers
def get_position(point):
    cumulative = 0.0
    best_pos = 0.0
    min_dist = float('inf')
    for i in range(len(coords) - 1):
        seg = LineString([coords[i], coords[i+1]])
        seg_len = seg.length
        p1, _ = nearest_points(seg, point)
        dist = point.distance(p1)
        if dist < min_dist:
            min_dist = dist
            seg_start = Point(coords[i][0], coords[i][1])
            frac = seg_start.distance(p1) / seg_len if seg_len > 0 else 0
            best_pos = (cumulative + frac * seg_len) / total_length
        cumulative += seg_len
    return best_pos

def pos_to_point(pos):
    target_length = pos * total_length
    cumulative = 0.0
    for i in range(len(coords) - 1):
        seg = LineString([coords[i], coords[i+1]])
        seg_len = seg.length
        if cumulative + seg_len >= target_length:
            frac = (target_length - cumulative) / seg_len
            x = coords[i][0] + frac * (coords[i+1][0] - coords[i][0])
            y = coords[i][1] + frac * (coords[i+1][1] - coords[i][1])
            return Point(x, y)
        cumulative += seg_len
    return Point(coords[-1][0], coords[-1][1])

s20_pos = get_position(s20.geometry)
s22_pos = get_position(s22.geometry)

print(f"\n=== SEARCHING FOR BEST ZENRIN POSITION ===")
print(f"  Searching between S20 (pos={s20_pos:.4f}) and S22 (pos={s22_pos:.4f})")

best_pos = s20_pos
best_dist = 0
for test_pos in [s20_pos + i * (s22_pos - s20_pos) / 200 for i in range(1, 200)]:
    test_pt = pos_to_point(test_pos)
    min_river_dist = float('inf')
    for _, rrow in rivers.iterrows():
        if rrow.geometry is None:
            continue
        d = test_pt.distance(rrow.geometry) * 111000
        if d < min_river_dist:
            min_river_dist = d
    # Also check distance from S20 — want at least 500m from S20
    d_s20 = test_pt.distance(s20.geometry) * 111000
    d_s22 = test_pt.distance(s22.geometry) * 111000
    if d_s20 < 500 or d_s22 < 500:
        continue
    if min_river_dist > best_dist:
        best_dist = min_river_dist
        best_pos = test_pos

best_pt = pos_to_point(best_pos)
d_s20 = best_pt.distance(s20.geometry) * 111000
d_s22 = best_pt.distance(s22.geometry) * 111000
print(f"  Best position: ({best_pt.y:.5f}, {best_pt.x:.5f})")
print(f"  Distance from river: {best_dist:.0f}m")
print(f"  Distance from S20: {d_s20:.0f}m")
print(f"  Distance from S22: {d_s22:.0f}m")

# Apply
print(f"\n=== MOVING ZENRIN ===")
for idx, row in stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Zenrin':
        old_y, old_x = row.geometry.y, row.geometry.x
        stations.at[idx, 'geometry'] = best_pt
        print(f"  ({old_y:.5f}, {old_x:.5f}) -> ({best_pt.y:.5f}, {best_pt.x:.5f})")

# Print S line around Zenrin
print(f"\n=== S LINE AROUND ZENRIN ===")
s_final = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
for _, row in s_final.iterrows():
    seq = int(row['sequence'])
    if 18 <= seq <= 24:
        print(f"  {row['station_id']} seq{seq:2d}  {row['name_en']:50s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing
print(f"\n=== SPACING AROUND ZENRIN ===")
s_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in s_final.iterrows() if 18 <= int(row['sequence']) <= 24]
for i in range(len(s_list)-1):
    dx = s_list[i+1][0] - s_list[i][0]
    dy = s_list[i+1][1] - s_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {s_list[i][3]} -> {s_list[i+1][3]}: {dist_m:.0f}m")

stations.to_file(path, driver='GPKG')
print("\nSaved")
