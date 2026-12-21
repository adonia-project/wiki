import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

p_geom = lines[lines['letter code'].astype(str).str.strip() == 'P'].iloc[0].geometry
coords = list(p_geom.coords)
total_length = p_geom.length

print(f"P line geometry:")
print(f"  Start: ({coords[0][1]:.5f}, {coords[0][0]:.5f})")
print(f"  End:   ({coords[-1][1]:.5f}, {coords[-1][0]:.5f})")
print(f"  Points: {len(coords)}")

p_stations = stations[stations['line_code'].astype(str).str.strip() == 'P'].sort_values('sequence')
print(f"\n=== CURRENT PORT LINE (P) — {len(p_stations)} stations ===")
for _, row in p_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence']) if row['sequence'] == row['sequence'] else -1
    print(f"  {sid:6s}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check ordering along line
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
            seg_start = P(coords[i][0], coords[i][1])
            frac = seg_start.distance(p1) / seg_len if seg_len > 0 else 0
            best_pos = (cumulative + frac * seg_len) / total_length
        cumulative += seg_len
    return best_pos

positions = []
for idx, row in p_stations.iterrows():
    pos = get_position(row.geometry)
    positions.append((idx, row, pos))

is_sorted = all(positions[i][2] <= positions[i+1][2] for i in range(len(positions)-1))
print(f"\n  Already in order: {is_sorted}")

# Hub check
print(f"\n=== P LINE HUB CHECK ===")
for idx, row in p_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    pt = row.geometry
    
    nearby = []
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'P':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            nearby.append((other_lc, other['station_id'], other['name_en'], d, other_ward))
    
    if nearby:
        has_tag = ' (P)' in name
        print(f"  {sid} seq{int(row['sequence']):2d}  {name}")
        print(f"    Ward: {ward}")
        for lc, osid, oname, d, oward in nearby:
            match = "MATCH" if oname == name or name in oname or oname in name else "MISMATCH"
            print(f"    {lc} {osid}: '{oname}' ({d:.0f}m) [{match}]")
        if has_tag:
            print(f"    -> Already has (P) tag")
        else:
            print(f"    -> NEEDS (P) TAG")
        print()

# Spacing — people mover (Nanko Port Town Line specs)
# 6-car AGT, ~45m train, spacing 300-700m typical
print(f"=== SPACING (people mover — 300m minimum OK) ===")
p_coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in p_stations.iterrows()]
for i in range(len(p_coords)-1):
    dx = p_coords[i+1][0] - p_coords[i][0]
    dy = p_coords[i+1][1] - p_coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 300:
        print(f"  TOO CLOSE (even for people mover): {p_coords[i][3]} {p_coords[i][2]} -> {p_coords[i+1][3]} {p_coords[i+1][2]} ({dist_m:.0f}m)")
    elif dist_m > 1500:
        print(f"  TOO FAR (for people mover): {p_coords[i][3]} {p_coords[i][2]} -> {p_coords[i+1][3]} {p_coords[i+1][2]} ({dist_m:.0f}m)")
    else:
        print(f"  OK: {p_coords[i][3]} {p_coords[i][2]} -> {p_coords[i+1][3]} {p_coords[i+1][2]} ({dist_m:.0f}m)")

# Duplicates
print(f"\n=== DUPLICATES ===")
dups = p_stations[p_stations.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")
