import geopandas as gpd
import sys
from shapely.geometry import Point
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

stations = gpd.read_file(path)
wards = gpd.read_file(wards_path)

# Find Tokuyama Hondori and Rokumanji on M line
m_tok = stations[(stations['line_code'].astype(str).str.strip() == 'M') & (stations['name_en'].str.strip().str.contains('Tokuyama Hondori'))].iloc[0]
m_rok = stations[(stations['line_code'].astype(str).str.strip() == 'M') & (stations['name_en'].str.strip().str.contains('Rokumanji'))].iloc[0]

mid_x = (m_tok.geometry.x + m_rok.geometry.x) / 2
mid_y = (m_tok.geometry.y + m_rok.geometry.y) / 2
mid_pt = Point(mid_x, mid_y)

print(f"=== ADDING MINAMI-ROKUMANJI ===")
print(f"  Midpoint: ({mid_y:.5f}, {mid_x:.5f})")

# Check ward
ward_name = 'Rokumanji'
for _, wrow in wards.iterrows():
    if mid_pt.within(wrow.geometry) or mid_pt.touches(wrow.geometry):
        ward_name = wrow['ward']
        break
print(f"  Ward: {ward_name}")

# Add to M line
new_m = {
    'station_id': 'M_NEW',
    'line_code': 'M',
    'sequence': 30,
    'name_en': 'Minami-Rokumanji (M)',
    'name_jp': '南六万寺',
    'ward': ward_name,
    'geometry': Point(mid_x, mid_y)
}

# Add to T line
new_t = {
    'station_id': 'T_NEW',
    'line_code': 'T',
    'sequence': 54,
    'name_en': 'Minami-Rokumanji (T)',
    'name_jp': '南六万寺',
    'ward': ward_name,
    'geometry': Point(mid_x, mid_y)
}

new_gdf = gpd.GeoDataFrame([new_m, new_t], geometry='geometry', crs=stations.crs)
stations = pd.concat([stations, new_gdf], ignore_index=True)

# Renumber M line
print(f"\n=== RENUMBERING M LINE ===")
m_indices = stations[stations['line_code'].astype(str).str.strip() == 'M'].sort_values('sequence').index
for new_seq, idx in enumerate(m_indices, 1):
    old_sid = str(stations.at[idx, 'station_id']).strip()
    new_sid = f'M{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {stations.at[idx, 'name_en']}")

# Renumber T line
print(f"\n=== RENUMBERING T LINE ===")
t_indices = stations[stations['line_code'].astype(str).str.strip() == 'T'].sort_values('sequence').index
for new_seq, idx in enumerate(t_indices, 1):
    old_sid = str(stations.at[idx, 'station_id']).strip()
    new_sid = f'T{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {stations.at[idx, 'name_en']}")

# Print M line around new station
print(f"\n=== M LINE AROUND MINAMI-ROKUMANJI ===")
m_final = stations[stations['line_code'].astype(str).str.strip() == 'M'].sort_values('sequence')
for _, row in m_final.iterrows():
    seq = int(row['sequence'])
    if 27 <= seq <= 33:
        print(f"  {row['station_id']} seq{seq:2d}  {row['name_en']:50s}  {row.get('name_jp','')}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Print T line around new station
print(f"\n=== T LINE AROUND MINAMI-ROKUMANJI ===")
t_final = stations[stations['line_code'].astype(str).str.strip() == 'T'].sort_values('sequence')
for _, row in t_final.iterrows():
    seq = int(row['sequence'])
    if 51 <= seq <= 57:
        print(f"  {row['station_id']} seq{seq:2d}  {row['name_en']:50s}  {row.get('name_jp','')}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing
print(f"\n=== M LINE SPACING ===")
m_section = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in m_final.iterrows() if 27 <= int(row['sequence']) <= 33]
for i in range(len(m_section)-1):
    dx = m_section[i+1][0] - m_section[i][0]
    dy = m_section[i+1][1] - m_section[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {m_section[i][3]} {m_section[i][2]} -> {m_section[i+1][3]} {m_section[i+1][2]}: {dist_m:.0f}m")

print(f"\n=== T LINE SPACING ===")
t_section = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in t_final.iterrows() if 51 <= int(row['sequence']) <= 57]
for i in range(len(t_section)-1):
    dx = t_section[i+1][0] - t_section[i][0]
    dy = t_section[i+1][1] - t_section[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {t_section[i][3]} {t_section[i][2]} -> {t_section[i+1][3]} {t_section[i+1][2]}: {dist_m:.0f}m")

# Hub check
print(f"\n=== HUB CHECK ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Minami-Rokumanji' in name:
        print(f"  {row['station_id']} '{name}' ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
        for _, other in stations.iterrows():
            if str(other.get('line_code', '')).strip() == str(row.get('line_code', '')).strip():
                continue
            d = other.geometry.distance(row.geometry) * 111000
            if d <= 300:
                print(f"    {other['line_code']} {other['station_id']}: '{other['name_en']}' ({d:.0f}m)")

print(f"\n  M line: {len(m_final)} stations")
print(f"  T line: {len(t_final)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
