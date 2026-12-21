import geopandas as gpd
import pandas as pd
import sys
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

# Check if there's a Nagato-cho on any line
print("=== SEARCHING FOR NAGATO-CHO ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Nagato' in name or 'nagato' in name.lower():
        print(f"  {row['station_id']} line={row['line_code']} seq={row['sequence']}: {name} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check P line geometry between P01 and P02
p_geom = lines[lines['letter code'].astype(str).str.strip() == 'P'].iloc[0].geometry
p_coords = list(p_geom.coords)

# Get P01 and P02 coordinates
p_stations = stations[stations['line_code'].astype(str).str.strip() == 'P'].sort_values('sequence')
p01 = p_stations[p_stations['sequence'] == 1].iloc[0]
p02 = p_stations[p_stations['sequence'] == 2].iloc[0]

print(f"\n=== P01-P02 GAP ===")
print(f"  P01 Minato-misaki: ({p01.geometry.y:.5f}, {p01.geometry.x:.5f})")
print(f"  P02 Funa-hashi:    ({p02.geometry.y:.5f}, {p02.geometry.x:.5f})")
dx = p02.geometry.x - p01.geometry.x
dy = p02.geometry.y - p01.geometry.y
dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
print(f"  Distance: {dist_m:.0f}m")

# Find midpoint along the line geometry
from shapely.geometry import LineString
from shapely.ops import nearest_points

# Find the position of P01 and P02 along the line
total_length = p_geom.length
cumulative = 0.0
p01_pos = 0.0
p02_pos = 0.0
for i in range(len(p_coords) - 1):
    seg = LineString([p_coords[i], p_coords[i+1]])
    seg_len = seg.length
    
    p1, _ = nearest_points(seg, p01.geometry)
    d = p01.geometry.distance(p1)
    if d < 0.001:
        seg_start = Point(p_coords[i][0], p_coords[i][1])
        frac = seg_start.distance(p1) / seg_len if seg_len > 0 else 0
        if abs((cumulative + frac * seg_len) / total_length - 0) < 0.1:
            p01_pos = (cumulative + frac * seg_len) / total_length
    
    p1, _ = nearest_points(seg, p02.geometry)
    d = p02.geometry.distance(p1)
    if d < 0.001:
        seg_start = Point(p_coords[i][0], p_coords[i][1])
        frac = seg_start.distance(p1) / seg_len if seg_len > 0 else 0
        p02_pos = (cumulative + frac * seg_len) / total_length
    
    cumulative += seg_len

# Find midpoint between P01 and P02 along the line
mid_pos = (p01_pos + p02_pos) / 2
print(f"  P01 position: {p01_pos:.4f}")
print(f"  P02 position: {p02_pos:.4f}")
print(f"  Midpoint position: {mid_pos:.4f}")

# Find the actual coordinate at the midpoint
target_length = mid_pos * total_length
cumulative = 0.0
mid_point = None
for i in range(len(p_coords) - 1):
    seg = LineString([p_coords[i], p_coords[i+1]])
    seg_len = seg.length
    if cumulative + seg_len >= target_length:
        frac = (target_length - cumulative) / seg_len
        mid_x = p_coords[i][0] + frac * (p_coords[i+1][0] - p_coords[i][0])
        mid_y = p_coords[i][1] + frac * (p_coords[i+1][1] - p_coords[i][1])
        mid_point = Point(mid_x, mid_y)
        break
    cumulative += seg_len

if mid_point:
    print(f"  Midpoint coords: ({mid_point.y:.5f}, {mid_point.x:.5f})")
    
    # Check which ward this is in
    wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
    wards = gpd.read_file(wards_path)
    for _, wrow in wards.iterrows():
        if mid_point.within(wrow.geometry):
            print(f"  Ward: {wrow['ward']}")
            break
    
    # Add the new station
    new_row = {
        'station_id': 'P_NEW',
        'line_code': 'P',
        'sequence': 2,  # Will be renumbered
        'name_en': 'Nagato-cho',
        'name_jp': '長門町',
        'ward': 'Minato',
        'lat': mid_point.y,
        'lon': mid_point.x,
        'geometry': mid_point
    }
    
    # Add to stations
    new_gdf = gpd.GeoDataFrame([new_row], geometry='geometry', crs=stations.crs)
    stations = pd.concat([stations, new_gdf], ignore_index=True)
    
    # Renumber P line
    p_indices = stations[stations['line_code'].astype(str).str.strip() == 'P'].sort_values('sequence').index
    for new_seq, idx in enumerate(p_indices, 1):
        stations.at[idx, 'sequence'] = new_seq
        stations.at[idx, 'station_id'] = f'P{new_seq:02d}'
    
    print(f"\n  ADDED: Nagato-cho at ({mid_point.y:.5f}, {mid_point.x:.5f})")
else:
    print("  Could not find midpoint!")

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

import pandas as pd
stations.to_file(path, driver='GPKG')
print("\nSaved")
