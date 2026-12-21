import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

# Get G line geometry
g_line = lines[lines['letter code'].astype(str).str.strip() == 'G'].iloc[0]
g_geom = g_line.geometry

# Get G line stations
g_stations = stations[stations['line_code'].astype(str).str.strip() == 'G'].copy()

# Project each station onto the G line to get its position along the line
# Use the line's coordinate array to determine order
from shapely.ops import nearest_points

# Get the line as a sequence of points
line_coords = list(g_geom.coords)
line_start = line_coords[0]
line_end = line_coords[-1]

print(f"G line starts at {line_start}")
print(f"G line ends at {line_end}")
print(f"G line has {len(line_coords)} coordinate points")

# For each station, find its position along the line (0 = start, 1 = end)
# by projecting onto the line and finding the nearest segment
def position_along_line(point, line_geom):
    """Find the fractional position of a point along a line (0=start, 1=end)"""
    from shapely.geometry import LineString, Point as P
    coords = list(line_geom.coords)
    min_dist = float('inf')
    best_pos = 0.0
    
    total_length = line_geom.length
    if total_length == 0:
        return 0.0, 0.0
    
    cumulative = 0.0
    for i in range(len(coords) - 1):
        seg_start = coords[i]
        seg_end = coords[i+1]
        seg = LineString([seg_start, seg_end])
        seg_len = seg.length
        
        p1, p2 = nearest_points(seg, point)
        dist = point.distance(p1)
        
        if dist < min_dist:
            min_dist = dist
            seg_start_pt = P(seg_start[0], seg_start[1])
            frac = seg_start_pt.distance(p1) / seg_len if seg_len > 0 else 0
            best_pos = (cumulative + frac * seg_len) / total_length
        
        cumulative += seg_len
    
    return best_pos, min_dist

# Sort stations by position along the line
print("\n=== G LINE STATIONS — CURRENT ORDER ===")
for _, row in g_stations.sort_values('sequence').iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    lat = row.geometry.y
    lon = row.geometry.x
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:45s}  {ward:15s}  ({lat:.5f}, {lon:.5f})")

# Calculate position along line for each station
print("\n=== CALCULATING POSITIONS ALONG G LINE ===")
positions = []
for idx, row in g_stations.iterrows():
    pos, dist = position_along_line(row.geometry, g_geom)
    positions.append((idx, row, pos, dist))
    
# Sort by position along line
positions.sort(key=lambda x: x[2])

print("\n=== G LINE STATIONS — SORTED BY LINE POSITION ===")
for i, (idx, row, pos, dist) in enumerate(positions, 1):
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    lat = row.geometry.y
    lon = row.geometry.x
    dist_m = dist * 111000
    print(f"  {i:2d}.  {sid}  {name:45s}  {ward:15s}  pos={pos:.4f}  ({dist_m:.0f}m from line)  ({lat:.5f}, {lon:.5f})")

# Check if Tedori Chuo is at the start
print("\n=== VERIFICATION ===")
first = positions[0]
last = positions[-1]
print(f"  First: {first[1].get('name_en', '')} (pos={first[2]:.4f})")
print(f"  Last:  {last[1].get('name_en', '')} (pos={last[2]:.4f})")

# Check if Tedori Chuo is first
tedori = [p for p in positions if 'Tedori Chuo' in str(p[1].get('name_en', ''))]
if tedori:
    print(f"  Tedori Chuo position: {positions.index(tedori[0])+1} (pos={tedori[0][2]:.4f})")

tobe_museum = [p for p in positions if 'Tobe Museum' in str(p[1].get('name_en', ''))]
if tobe_museum:
    print(f"  Tobe Museum position: {positions.index(tobe_museum[0])+1} (pos={tobe_museum[0][2]:.4f})")

# Apply the new ordering
print("\n=== APPLYING NEW ORDERING ===")
for new_seq, (idx, row, pos, dist) in enumerate(positions, 1):
    old_seq = int(row['sequence'])
    old_sid = str(row['station_id']).strip()
    new_sid = f'G{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_seq != new_seq:
        print(f"  {old_sid} seq{old_seq} -> {new_sid} seq{new_seq}: {row.get('name_en', '')}")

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
coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in g_final.iterrows()]
for i in range(len(coords)-1):
    dx = coords[i+1][0] - coords[i][0]
    dy = coords[i+1][1] - coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    status = "OK" if 500 <= dist_m <= 4000 else ("TOO CLOSE" if dist_m < 500 else "TOO FAR")
    if status != "OK":
        print(f"  {status}: {coords[i][3]} {coords[i][2]} -> {coords[i+1][3]} {coords[i+1][2]} ({dist_m:.0f}m)")

# Check duplicates
print("\n=== DUPLICATES ===")
dups = g_final[g_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

stations.to_file(path, driver='GPKG')
print(f"\nSaved {len(stations)} stations")
