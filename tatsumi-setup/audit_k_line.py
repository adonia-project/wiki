import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

k_geom = lines[lines['letter code'].astype(str).str.strip() == 'K'].iloc[0].geometry
coords = list(k_geom.coords)
total_length = k_geom.length

print(f"K line geometry: {len(coords)} points")
print(f"  Start: ({coords[0][1]:.5f}, {coords[0][0]:.5f})")
print(f"  End:   ({coords[-1][1]:.5f}, {coords[-1][0]:.5f})")

# Find Tokai
k_stations = stations[stations['line_code'].astype(str).str.strip() == 'K'].sort_values('sequence')
print(f"\n=== CURRENT K LINE ({len(k_stations)} stations) ===")
for _, row in k_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence']) if row['sequence'] == row['sequence'] else -1
    print(f"  {sid:6s}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Find which end is Tokai
from shapely.geometry import Point
tokai = k_stations[k_stations['name_en'].str.strip() == 'Tokai']
if len(tokai) > 0:
    tokai = tokai.iloc[0]
    d_start = tokai.geometry.distance(Point(coords[0][0], coords[0][1])) * 111000
    d_end = tokai.geometry.distance(Point(coords[-1][0], coords[-1][1])) * 111000
    print(f"\n  Tokai: ({tokai.geometry.y:.5f}, {tokai.geometry.x:.5f})")
    print(f"    Distance to line start: {d_start:.0f}m")
    print(f"    Distance to line end:   {d_end:.0f}m")

# Calculate position along line for each station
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

# Check if Tokai is at start or end — if at end, reverse
tokai_pos = get_position(tokai.geometry)
print(f"  Tokai position along line: {tokai_pos:.4f} (0=start, 1=end)")

# If Tokai is at the end, we need to reverse
reverse = tokai_pos > 0.5
if reverse:
    print(f"  -> Tokai is at the END, will reverse numbering")
else:
    print(f"  -> Tokai is at the START, normal numbering")

# Sort stations by position
positions = []
for idx, row in k_stations.iterrows():
    pos = get_position(row.geometry)
    if reverse:
        pos = 1.0 - pos
    positions.append((idx, row, pos))

positions.sort(key=lambda x: x[2])

print(f"\n=== K LINE SORTED (from Tokai) ===")
for i, (idx, row, pos) in enumerate(positions, 1):
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    print(f"  {i:2d}.  {row['station_id']:6s}  {name:50s}  {ward:15s}  pos={pos:.4f}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Now check hubs for K line
print(f"\n=== K LINE HUB CHECK ===")
for idx, row in k_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    pt = row.geometry
    
    nearby = []
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'K':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            nearby.append((other_lc, other['station_id'], other['name_en'], d, other_ward))
    
    if nearby:
        has_tag = ' (K)' in name
        print(f"  {sid} seq{int(row['sequence']):2d}  {name}")
        print(f"    Ward: {ward}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
        for lc, osid, oname, d, oward in nearby:
            match = "MATCH" if oname == name or name in oname or oname in name else "MISMATCH"
            print(f"    {lc} {osid}: '{oname}' ({d:.0f}m) [{match}]")
        if has_tag:
            print(f"    -> Already has (K) tag")
        else:
            # Check if any mismatch
            mismatches = [n for _, _, n, _, _ in nearby if n != name and name not in n and n not in name]
            if mismatches:
                print(f"    -> NEEDS (K) TAG")
        print()

# Apply new numbering
print(f"\n=== APPLYING NEW NUMBERING ===")
for new_seq, (idx, row, pos) in enumerate(positions, 1):
    old_sid = str(row['station_id']).strip()
    new_sid = f'K{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {row.get('name_en','')}")

# Print final K line
print(f"\n=== FINAL K LINE ===")
k_final = stations[stations['line_code'].astype(str).str.strip() == 'K'].sort_values('sequence')
for _, row in k_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check spacing
print(f"\n=== SPACING ===")
k_coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in k_final.iterrows()]
all_ok = True
for i in range(len(k_coords)-1):
    dx = k_coords[i+1][0] - k_coords[i][0]
    dy = k_coords[i+1][1] - k_coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 500:
        all_ok = False
        print(f"  TOO CLOSE: {k_coords[i][3]} {k_coords[i][2]} -> {k_coords[i+1][3]} {k_coords[i+1][2]} ({dist_m:.0f}m)")
    elif dist_m > 4000:
        all_ok = False
        print(f"  TOO FAR: {k_coords[i][3]} {k_coords[i][2]} -> {k_coords[i+1][3]} {k_coords[i+1][2]} ({dist_m:.0f}m)")
if all_ok:
    print("  All spacing OK (500m-4000m)")

# Duplicates
print(f"\n=== DUPLICATES ===")
dups = k_final[k_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

stations.to_file(path, driver='GPKG')
print(f"\nSaved")
