import geopandas as gpd
import sys
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'

stations = gpd.read_file(path)

# Find N24 Shou to get exact coordinates
shou_n = stations[(stations['name_en'].str.strip() == 'Shou') & (stations['line_code'].astype(str).str.strip() == 'N')]
if len(shou_n) == 0:
    print("ERROR: Shou not found on N line")
    sys.exit(1)

shou_n = shou_n.iloc[0]
print(f"=== ADDING SHOU TO S LINE ===")
print(f"  N24 Shou coords: ({shou_n.geometry.y:.5f}, {shou_n.geometry.x:.5f})")
print(f"  Ward: {shou_n.get('ward','?')}")

# Add new S line station at Shou's location
new_station = {
    'station_id': 'S_NEW',
    'line_code': 'S',
    'sequence': 21,  # Will be renumbered
    'name_en': 'Shou (S)',
    'name_jp': '庄',
    'ward': shou_n.get('ward', 'Minami'),
    'geometry': Point(shou_n.geometry.x, shou_n.geometry.y)
}

new_gdf = gpd.GeoDataFrame([new_station], geometry='geometry', crs=stations.crs)
import pandas as pd
stations = pd.concat([stations, new_gdf], ignore_index=True)

# Renumber S line by sequence (the new station has seq 21, pushing Zenrin to 22, etc.)
print("\n=== RENUMBERING S LINE ===")
s_indices = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence').index
for new_seq, idx in enumerate(s_indices, 1):
    old_sid = str(stations.at[idx, 'station_id']).strip()
    new_sid = f'S{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {stations.at[idx, 'name_en']}")

# Print final S line
print(f"\n=== FINAL S LINE ===")
s_final = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
for _, row in s_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing around the new station
print(f"\n=== SPACING AROUND SHOU ===")
s_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in s_final.iterrows() if 18 <= int(row['sequence']) <= 25]
for i in range(len(s_list)-1):
    dx = s_list[i+1][0] - s_list[i][0]
    dy = s_list[i+1][1] - s_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {s_list[i][3]} {s_list[i][2]} -> {s_list[i+1][3]} {s_list[i+1][2]}: {dist_m:.0f}m")

# Hub check for Shou (S)
print(f"\n=== SHOU HUB CHECK ===")
shou_s = stations[(stations['name_en'].str.strip() == 'Shou (S)') & (stations['line_code'].astype(str).str.strip() == 'S')]
if len(shou_s) > 0:
    shou_s = shou_s.iloc[0]
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'S':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(shou_s.geometry) * 111000
        if d <= 300 and other_ward == str(shou_s.get('ward','')):
            print(f"  {other_lc} {other['station_id']}: '{other['name_en']}' ({d:.0f}m)")

stations.to_file(path, driver='GPKG')
print(f"\nTotal S line: {len(s_final)} stations")
print("Saved")
