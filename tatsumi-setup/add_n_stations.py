import geopandas as gpd
import sys
from shapely.geometry import Point
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

stations = gpd.read_file(path)
wards = gpd.read_file(wards_path)

# 1. Add Kashi (N) at S11 Kashi's location
print("=== ADDING KASHI (N) ===")
s_kashi = stations[(stations['name_en'].str.strip() == 'Kashi') & (stations['line_code'].astype(str).str.strip() == 'S')]
if len(s_kashi) > 0:
    s_kashi = s_kashi.iloc[0]
    print(f"  S11 Kashi: ({s_kashi.geometry.y:.5f}, {s_kashi.geometry.x:.5f}) ward={s_kashi.get('ward','?')}")
    
    new_kashi = {
        'station_id': 'N_NEW',
        'line_code': 'N',
        'sequence': 11,  # Between N10 Iwakura and N11 Asuka-jima
        'name_en': 'Kashi (N)',
        'name_jp': '樫',
        'ward': s_kashi.get('ward', 'Sugamo'),
        'geometry': Point(s_kashi.geometry.x, s_kashi.geometry.y)
    }
    print(f"  Adding Kashi (N) at ({s_kashi.geometry.y:.5f}, {s_kashi.geometry.x:.5f})")

# 2. Add station in Aigawa-Kuninushi gap
print(f"\n=== ADDING HIGASHI GAP STATION ===")
n_aigawa = stations[(stations['line_code'].astype(str).str.strip() == 'N') & (stations['name_en'].str.strip() == 'Aigawa')].iloc[0]
n_kuninushi = stations[(stations['line_code'].astype(str).str.strip() == 'N') & (stations['name_en'].str.strip().str.contains('Kuninushi'))].iloc[0]

mid_x = (n_aigawa.geometry.x + n_kuninushi.geometry.x) / 2
mid_y = (n_aigawa.geometry.y + n_kuninushi.geometry.y) / 2
mid_pt = Point(mid_x, mid_y)

ward_name = 'Higashi'
for _, wrow in wards.iterrows():
    if mid_pt.within(wrow.geometry) or mid_pt.touches(wrow.geometry):
        ward_name = wrow['ward']
        break

print(f"  Midpoint: ({mid_y:.5f}, {mid_x:.5f}) ward={ward_name}")
print(f"  Aigawa: ({n_aigawa.geometry.y:.5f}, {n_aigawa.geometry.x:.5f})")
print(f"  Kuninushi: ({n_kuninushi.geometry.y:.5f}, {n_kuninushi.geometry.x:.5f})")

# Name for the gap station — Higashi ward, between Aigawa and Kuninushi
# Aigawa = 合沢 (meeting river), Kuninushi = 国主 (lord of the land)
# This is in Higashi (east) ward — a station name that fits the area
new_gap = {
    'station_id': 'N_NEW2',
    'line_code': 'N',
    'sequence': 20,  # Between Aigawa and Kuninushi
    'name_en': 'Higashi-Yamada',
    'name_jp': '東山田',
    'ward': ward_name,
    'geometry': mid_pt
}
print(f"  Adding Higashi-Yamada (N) at ({mid_y:.5f}, {mid_x:.5f})")

# Add both stations
new_gdf = gpd.GeoDataFrame([new_kashi, new_gap], geometry='geometry', crs=stations.crs)
stations = pd.concat([stations, new_gdf], ignore_index=True)

# Renumber N line
print(f"\n=== RENUMBERING N LINE ===")
n_indices = stations[stations['line_code'].astype(str).str.strip() == 'N'].sort_values('sequence').index
for new_seq, idx in enumerate(n_indices, 1):
    old_sid = str(stations.at[idx, 'station_id']).strip()
    new_sid = f'N{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {stations.at[idx, 'name_en']}")

# Print final N line
print(f"\n=== FINAL N LINE ===")
n_final = stations[stations['line_code'].astype(str).str.strip() == 'N'].sort_values('sequence')
for _, row in n_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing around new stations
print(f"\n=== SPACING AROUND KASHI ===")
n_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in n_final.iterrows() if 8 <= int(row['sequence']) <= 14]
for i in range(len(n_list)-1):
    dx = n_list[i+1][0] - n_list[i][0]
    dy = n_list[i+1][1] - n_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {n_list[i][3]} {n_list[i][2]} -> {n_list[i+1][3]} {n_list[i+1][2]}: {dist_m:.0f}m")

print(f"\n=== SPACING AROUND HIGASHI-YAMADA ===")
n_list2 = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in n_final.iterrows() if 17 <= int(row['sequence']) <= 22]
for i in range(len(n_list2)-1):
    dx = n_list2[i+1][0] - n_list[i][0]
    dy = n_list2[i+1][1] - n_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {n_list2[i][3]} {n_list2[i][2]} -> {n_list2[i+1][3]} {n_list2[i+1][2]}: {dist_m:.0f}m")

# Hub check for Kashi (N)
print(f"\n=== KASHI HUB CHECK ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Kashi (N)':
        for _, other in stations.iterrows():
            if str(other.get('line_code', '')).strip() == 'N':
                continue
            d = other.geometry.distance(row.geometry) * 111000
            if d <= 300:
                print(f"  {other['line_code']} {other['station_id']}: '{other['name_en']}' ({d:.0f}m)")

print(f"\n  N line: {len(n_final)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
