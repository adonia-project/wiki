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

# Get all P stations and sort by position along line
p_stations = stations[stations['line_code'].astype(str).str.strip() == 'P'].copy()
positions = []
for idx, row in p_stations.iterrows():
    pos = get_position(row.geometry)
    positions.append((idx, row, pos))

positions.sort(key=lambda x: x[2])

print("=== REORDERING P LINE ===")
for new_seq, (idx, row, pos) in enumerate(positions, 1):
    old_sid = str(row['station_id']).strip()
    new_sid = f'P{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    name = str(row.get('name_en', '')).strip()
    print(f"  {new_sid} seq{new_seq}  {name:50s}  pos={pos:.4f}")

# Print final P line
print(f"\n=== FINAL P LINE ===")
p_final = stations[stations['line_code'].astype(str).str.strip() == 'P'].sort_values('sequence')
for _, row in p_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing
print(f"\n=== SPACING ===")
p_coords_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in p_final.iterrows()]
for i in range(len(p_coords_list)-1):
    dx = p_coords_list[i+1][0] - p_coords_list[i][0]
    dy = p_coords_list[i+1][1] - p_coords_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {p_coords_list[i][3]} {p_coords_list[i][2]} -> {p_coords_list[i+1][3]} {p_coords_list[i+1][2]}: {dist_m:.0f}m")

stations.to_file(path, driver='GPKG')
print("\nSaved")
