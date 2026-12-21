import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

n_geom = lines[lines['letter code'].astype(str).str.strip() == 'N'].iloc[0].geometry
coords = list(n_geom.coords)
total_length = n_geom.length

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

# Get all N stations and sort by position
n_stations = stations[stations['line_code'].astype(str).str.strip() == 'N'].copy()
positions = []
for idx, row in n_stations.iterrows():
    pos = get_position(row.geometry)
    positions.append((idx, row, pos))

positions.sort(key=lambda x: x[2])

print("=== REORDERING N LINE BY POSITION ===")
for new_seq, (idx, row, pos) in enumerate(positions, 1):
    old_sid = str(row['station_id']).strip()
    new_sid = f'N{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    name = str(row.get('name_en', '')).strip()
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {name} pos={pos:.4f}")

# Print final N line
print(f"\n=== FINAL N LINE ===")
n_final = stations[stations['line_code'].astype(str).str.strip() == 'N'].sort_values('sequence')
for _, row in n_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing
print(f"\n=== SPACING ===")
n_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in n_final.iterrows()]
for i in range(len(n_list)-1):
    dx = n_list[i+1][0] - n_list[i][0]
    dy = n_list[i+1][1] - n_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    marker = ""
    if dist_m < 500:
        marker = " <-- TOO CLOSE"
    elif dist_m > 4000:
        marker = " <-- TOO FAR"
    print(f"  {n_list[i][3]} {n_list[i][2]} -> {n_list[i+1][3]} {n_list[i+1][2]}: {dist_m:.0f}m{marker}")

print(f"\n  N line: {len(n_final)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
