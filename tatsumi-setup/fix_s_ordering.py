import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

# Tag N24 Shou with (N)
print("=== TAGGING N24 SHOU ===")
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() == 'N' and str(row.get('name_en', '')).strip() == 'Shou':
        stations.at[idx, 'name_en'] = 'Shou (N)'
        print(f"  N24: 'Shou' -> 'Shou (N)'")

# Fix S line ordering: Byakudou-cho → Shou (S) → Zenrin → Nakamori
# Carl wants this order, not the position-based order
# Currently: S20 Byakudou-cho (S), S21 Zenrin, S22 Shou (S), S23 Nakamori
# Should be: S20 Byakudou-cho (S), S21 Shou (S), S22 Zenrin, S23 Nakamori

print("\n=== FIXING S LINE ORDERING ===")
s_stations = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence').copy()

# Find the three stations to reorder
shou_idx = None
zenrin_idx = None
nakamori_idx = None
byakudou_idx = None

for idx, row in s_stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Shou (S)':
        shou_idx = idx
    elif name == 'Zenrin':
        zenrin_idx = idx
    elif name == 'Nakamori':
        nakamori_idx = idx
    elif name == 'Byakudou-cho (S)':
        byakudou_idx = idx

print(f"  Byakudou-cho (S): seq={stations.at[byakudou_idx, 'sequence']}")
print(f"  Shou (S):         seq={stations.at[shou_idx, 'sequence']}")
print(f"  Zenrin:           seq={stations.at[zenrin_idx, 'sequence']}")
print(f"  Nakamori:         seq={stations.at[nakamori_idx, 'sequence']}")

# Swap: Shou should be seq 21, Zenrin seq 22
# Currently Shou is 22, Zenrin is 21
stations.at[shou_idx, 'sequence'] = 21
stations.at[zenrin_idx, 'sequence'] = 22

print(f"\n  After swap:")
print(f"  Shou (S):  seq=21")
print(f"  Zenrin:    seq=22")

# Renumber S line to make sure everything is sequential
print("\n=== RENUMBERING S LINE ===")
s_indices = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence').index
for new_seq, idx in enumerate(s_indices, 1):
    old_sid = str(stations.at[idx, 'station_id']).strip()
    new_sid = f'S{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {stations.at[idx, 'name_en']}")

# Print S line around the fixed area
print(f"\n=== S LINE AROUND FIX ===")
s_final = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
for _, row in s_final.iterrows():
    seq = int(row['sequence'])
    if 18 <= seq <= 25:
        print(f"  {row['station_id']} seq{seq:2d}  {row['name_en']:50s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Print N line around Shou
print(f"\n=== N LINE AROUND SHOU ===")
n_final = stations[stations['line_code'].astype(str).str.strip() == 'N'].sort_values('sequence')
for _, row in n_final.iterrows():
    seq = int(row['sequence'])
    if 22 <= seq <= 26:
        print(f"  {row['station_id']} seq{seq:2d}  {row['name_en']:50s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing around the fix
print(f"\n=== S LINE SPACING ===")
s_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in s_final.iterrows() if 18 <= int(row['sequence']) <= 25]
for i in range(len(s_list)-1):
    dx = s_list[i+1][0] - s_list[i][0]
    dy = s_list[i+1][1] - s_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {s_list[i][3]} {s_list[i][2]} -> {s_list[i+1][3]} {s_list[i+1][2]}: {dist_m:.0f}m")

stations.to_file(path, driver='GPKG')
print("\nSaved")
