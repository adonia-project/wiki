import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

g_geom = lines[lines['letter code'].astype(str).str.strip() == 'G'].iloc[0].geometry
t_geom = lines[lines['letter code'].astype(str).str.strip() == 'T'].iloc[0].geometry

# Find Tenman and Harado on T line
print("=== FINDING TENMAN AND HARADO ON T LINE ===")
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    lc = str(row.get('line_code', '')).strip()
    if lc == 'T' and name in ('Tenman', 'Harado'):
        d_t = row.geometry.distance(t_geom) * 111000
        d_g = row.geometry.distance(g_geom) * 111000
        print(f"  {row['station_id']} '{name}' line={lc} seq={row['sequence']}")
        print(f"    Coords: ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
        print(f"    Distance to T: {d_t:.0f}m")
        print(f"    Distance to G: {d_g:.0f}m")
        
        # Find their position along G line
        from shapely.geometry import LineString, Point as P
        from shapely.ops import nearest_points
        coords = list(g_geom.coords)
        total_length = g_geom.length
        cumulative = 0.0
        best_pos = 0.0
        min_dist = float('inf')
        for i in range(len(coords) - 1):
            seg = LineString([coords[i], coords[i+1]])
            seg_len = seg.length
            p1, _ = nearest_points(seg, row.geometry)
            dist = row.geometry.distance(p1)
            if dist < min_dist:
                min_dist = dist
                seg_start = P(coords[i][0], coords[i][1])
                frac = seg_start.distance(p1) / seg_len if seg_len > 0 else 0
                best_pos = (cumulative + frac * seg_len) / total_length
            cumulative += seg_len
        print(f"    Position along G line: {best_pos:.4f} (0=start, 1=end)")

# Now reassign them to G
print("\n=== REASSIGNING TO G LINE ===")
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    lc = str(row.get('line_code', '')).strip()
    if lc == 'T' and name == 'Tenman':
        stations.at[idx, 'line_code'] = 'G'
        stations.at[idx, 'name_en'] = 'Minami Okami'
        print(f"  {row['station_id']} 'Tenman' -> G line, renamed to 'Minami Okami'")
    elif lc == 'T' and name == 'Harado':
        stations.at[idx, 'line_code'] = 'G'
        print(f"  {row['station_id']} 'Harado' -> G line")

# Now re-sort G line by position along the line
print("\n=== REORDERING G LINE BY POSITION ===")
g_stations = stations[stations['line_code'].astype(str).str.strip() == 'G'].copy()

from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points

coords = list(g_geom.coords)
total_length = g_geom.length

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
for idx, row in g_stations.iterrows():
    pos = get_position(row.geometry)
    positions.append((idx, row, pos))

positions.sort(key=lambda x: x[2])

for new_seq, (idx, row, pos) in enumerate(positions, 1):
    old_sid = str(row['station_id']).strip()
    old_name = str(row.get('name_en', '')).strip()
    new_sid = f'G{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {old_name} (pos={pos:.4f})")

# Print final G line
print("\n=== FINAL G LINE ===")
g_final = stations[stations['line_code'].astype(str).str.strip() == 'G'].sort_values('sequence')
for _, row in g_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    lat = row.geometry.y
    lon = row.geometry.x
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:45s}  {ward:15s}  ({lat:.5f}, {lon:.5f})")

# Check spacing
print("\n=== SPACING ===")
g_coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in g_final.iterrows()]
all_ok = True
for i in range(len(g_coords)-1):
    dx = g_coords[i+1][0] - g_coords[i][0]
    dy = g_coords[i+1][1] - g_coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 500:
        all_ok = False
        print(f"  TOO CLOSE: {g_coords[i][3]} {g_coords[i][2]} -> {g_coords[i+1][3]} {g_coords[i+1][2]} ({dist_m:.0f}m)")
    elif dist_m > 4000:
        all_ok = False
        print(f"  TOO FAR: {g_coords[i][3]} {g_coords[i][2]} -> {g_coords[i+1][3]} {g_coords[i+1][2]} ({dist_m:.0f}m)")
if all_ok:
    print("  All spacing OK (500m-4000m)")

# Renumber T line
print("\n=== RENUMBERING T LINE ===")
t_indices = stations[stations['line_code'].astype(str).str.strip() == 'T'].sort_values('sequence').index
for new_seq, idx in enumerate(t_indices, 1):
    old_sid = str(stations.at[idx, 'station_id']).strip()
    new_sid = f'T{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {stations.at[idx, 'name_en']}")

# Duplicate check
print("\n=== G LINE DUPLICATES ===")
dups = g_final[g_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

# Counts
print("\n=== LINE COUNTS ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    count = len(stations[stations['line_code'].astype(str).str.strip() == lc])
    print(f"  {lc}: {count}")

print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
