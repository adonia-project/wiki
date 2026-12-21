import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

s_geom = lines[lines['letter code'].astype(str).str.strip() == 'S'].iloc[0].geometry
coords = list(s_geom.coords)
total_length = s_geom.length

print(f"S line geometry:")
print(f"  Start: ({coords[0][1]:.5f}, {coords[0][0]:.5f})")
print(f"  End:   ({coords[-1][1]:.5f}, {coords[-1][0]:.5f})")
print(f"  Points: {len(coords)}")

s_stations = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
print(f"\n=== CURRENT SHITAYANAGI LINE (S) — {len(s_stations)} stations ===")
for _, row in s_stations.iterrows():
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
    return best_pos, min_dist

print(f"\n=== POSITION ALONG LINE ===")
positions = []
for idx, row in s_stations.iterrows():
    pos, dist = get_position(row.geometry)
    positions.append((idx, row, pos, dist * 111000))

is_sorted = all(positions[i][2] <= positions[i+1][2] for i in range(len(positions)-1))
print(f"  Already in order: {is_sorted}")

if not is_sorted:
    print("  OUT OF ORDER:")
    for i in range(len(positions)-1):
        if positions[i][2] > positions[i+1][2]:
            print(f"    {positions[i][1]['station_id']} {positions[i][1]['name_en']} (pos={positions[i][2]:.4f})")
            print(f"      > {positions[i+1][1]['station_id']} {positions[i+1][1]['name_en']} (pos={positions[i+1][2]:.4f})")

# Orphan check
print(f"\n=== ORPHAN CHECK ===")
for idx, row, pos, dist in positions:
    if dist > 500:
        print(f"  {row['station_id']} '{row['name_en']}' is {dist:.0f}m from S line!")

# Hub check
print(f"\n=== S LINE HUB CHECK ===")
for idx, row in s_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    pt = row.geometry
    
    nearby = []
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'S':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            nearby.append((other_lc, other['station_id'], other['name_en'], d, other_ward))
    
    if nearby:
        has_tag = ' (S)' in name
        all_match = True
        for lc, osid, oname, d, oward in nearby:
            match = "MATCH" if oname == name or name in oname or oname in name else "MISMATCH"
            if match == "MISMATCH":
                all_match = False
        
        print(f"  {sid} seq{int(row['sequence']):2d}  {name}")
        print(f"    Ward: {ward}")
        for lc, osid, oname, d, oward in nearby:
            match = "MATCH" if oname == name or name in oname or oname in name else "MISMATCH"
            print(f"    {lc} {osid}: '{oname}' ({d:.0f}m) [{match}]")
        if has_tag:
            print(f"    -> Already has (S) tag")
        else:
            print(f"    -> NEEDS (S) TAG")
        print()

# Spacing
print(f"=== SPACING ===")
s_coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in s_stations.iterrows()]
for i in range(len(s_coords)-1):
    dx = s_coords[i+1][0] - s_coords[i][0]
    dy = s_coords[i+1][1] - s_coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 500:
        gap = dist_m - 200
        print(f"  TOO CLOSE: {s_coords[i][3]} {s_coords[i][2]} -> {s_coords[i+1][3]} {s_coords[i+1][2]} ({dist_m:.0f}m, {gap:.0f}m between platforms)")
    elif dist_m > 4000:
        print(f"  TOO FAR: {s_coords[i][3]} {s_coords[i][2]} -> {s_coords[i+1][3]} {s_coords[i+1][2]} ({dist_m:.0f}m)")

# Duplicates
print(f"\n=== DUPLICATES ===")
dups = s_stations[s_stations.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

# Suspicious names
print(f"\n=== SUSPICIOUS NAMES ===")
for _, row in s_stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    if name in ('XX', 'None', '', 'nan') or len(name) < 2:
        print(f"  {row['station_id']}: '{name}' (ward={ward})")
    elif ward in ('None', '', 'nan'):
        print(f"  {row['station_id']}: '{name}' (NO WARD: {ward})")
    elif name.startswith('S-New') or name.startswith('s-new'):
        print(f"  {row['station_id']}: '{name}' (placeholder)")

# Ward distribution
print(f"\n=== WARD DISTRIBUTION ===")
for ward in sorted(s_stations['ward'].astype(str).str.strip().unique()):
    count = len(s_stations[s_stations['ward'].astype(str).str.strip() == ward])
    print(f"  {ward}: {count} stations")

print(f"\nTotal S line: {len(s_stations)} stations")
