import geopandas as gpd
import sys
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
rivers_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\RIVERS NOT STALE.gpkg'

stations = gpd.read_file(path)
rivers = gpd.read_file(rivers_path)

# Zenrin current position
zenrin = stations[stations['name_en'].str.strip() == 'Zenrin'].iloc[0]
print(f"=== ZENRIN CURRENT POSITION ===")
print(f"  Coords: ({zenrin.geometry.y:.5f}, {zenrin.geometry.x:.5f})")
print(f"  Ward: {zenrin.get('ward','?')}")

# Check distance to nearest river
print(f"\n=== RIVER DISTANCE CHECK ===")
min_dist = float('inf')
nearest_river = None
for _, rrow in rivers.iterrows():
    d = zenrin.geometry.distance(rrow.geometry) * 111000
    if d < min_dist:
        min_dist = d
        nearest_river = rrow

if min_dist < 100:
    print(f"  Zenrin is IN or ON a river ({min_dist:.0f}m from nearest river)")
else:
    print(f"  Zenrin is {min_dist:.0f}m from nearest river")

# Find the S line geometry
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
lines = gpd.read_file(lines_path)
s_geom = lines[lines['letter code'].astype(str).str.strip() == 'S'].iloc[0].geometry
coords = list(s_geom.coords)
total_length = s_geom.length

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

# Get surrounding stations
s_stations = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
s20 = s_stations[s_stations['sequence'] == 20].iloc[0]  # Byakudou-cho (S)
s21 = s_stations[s_stations['sequence'] == 21].iloc[0]  # Zenrin
s22 = s_stations[s_stations['sequence'] == 22].iloc[0]  # Nakamori

s20_pos = get_position(s20.geometry)
s21_pos = get_position(s21.geometry)
s22_pos = get_position(s22.geometry)

print(f"\n=== CONTEXT ===")
print(f"  S20 Byakudou-cho (S): pos={s20_pos:.4f} ({s20.geometry.y:.5f}, {s20.geometry.x:.5f})")
print(f"  S21 Zenrin:           pos={s21_pos:.4f} ({s21.geometry.y:.5f}, {s21.geometry.x:.5f})")
print(f"  S22 Nakamori:         pos={s22_pos:.4f} ({s22.geometry.y:.5f}, {s22.geometry.x:.5f})")

# Check river intersection with S line
print(f"\n=== RIVER INTERSECTIONS NEAR ZENRIN ===")
# Check a section of the S line around Zenrin's position
for _, rrow in rivers.iterrows():
    # Check if the river intersects the S line near Zenrin
    if rrow.geometry is None:
        continue
    # Get a section of S line around Zenrin
    search_radius = 0.005  # ~500m
    zenrin_pt = s21.geometry
    # Check if river is within 500m of Zenrin
    d = rrow.geometry.distance(zenrin_pt) * 111000
    if d < 500:
        print(f"  River at {d:.0f}m from Zenrin")
        # Find where the S line crosses this river
        if s_geom.intersects(rrow.geometry):
            intersection = s_geom.intersection(rrow.geometry)
            print(f"    S line crosses this river at: {intersection}")
            # Find the position along the line of the crossing
            if hasattr(intersection, 'geoms'):
                for geom in intersection.geoms:
                    cross_pos = get_position(geom)
                    print(f"    Crossing at pos={cross_pos:.4f} ({geom.y:.5f}, {geom.x:.5f})")
            elif hasattr(intersection, 'x'):
                cross_pos = get_position(intersection)
                print(f"    Crossing at pos={cross_pos:.4f} ({intersection.y:.5f}, {intersection.x:.5f})")

# Try to find a better position for Zenrin — move it along the S line away from the river
# Check positions from S20 to S22 and find the one furthest from rivers
print(f"\n=== SEARCHING FOR BETTER ZENRIN POSITION ===")
best_pos = s21_pos
best_dist = 0
for test_pos in [s20_pos + i * (s22_pos - s20_pos) / 100 for i in range(1, 100)]:
    test_pt = pos_to_point(test_pos)
    min_river_dist = float('inf')
    for _, rrow in rivers.iterrows():
        if rrow.geometry is None:
            continue
        d = test_pt.distance(rrow.geometry) * 111000
        if d < min_river_dist:
            min_river_dist = d
    if min_river_dist > best_dist:
        best_dist = min_river_dist
        best_pos = test_pos

best_pt = pos_to_point(best_pos)
print(f"  Best position: pos={best_pos:.4f} ({best_pt.y:.5f}, {best_pt.x:.5f})")
print(f"  Distance from river: {best_dist:.0f}m")

# Check spacing at this position
d_to_s20 = s20.geometry.distance(best_pt) * 111000
d_to_s22 = best_pt.distance(s22.geometry) * 111000
print(f"  Distance to S20 Byakudou-cho (S): {d_to_s20:.0f}m")
print(f"  Distance to S22 Nakamori: {d_to_s22:.0f}m")

# Apply the move
print(f"\n=== MOVING ZENRIN ===")
for idx, row in stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Zenrin':
        old_y, old_x = row.geometry.y, row.geometry.x
        stations.at[idx, 'geometry'] = best_pt
        print(f"  Zenrin: ({old_y:.5f}, {old_x:.5f}) -> ({best_pt.y:.5f}, {best_pt.x:.5f})")

# Print final S line around Zenrin
print(f"\n=== S LINE AROUND ZENRIN ===")
s_final = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
for _, row in s_final.iterrows():
    seq = int(row['sequence'])
    if 18 <= seq <= 24:
        print(f"  {row['station_id']} seq{seq:2d}  {row['name_en']:50s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

stations.to_file(path, driver='GPKG')
print("\nSaved")
