import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Find Nagatacho on C and D lines
print("=== SEARCHING FOR NAGATACHO ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Nagata' in name:
        lc = str(row.get('line_code', '')).strip()
        ward = str(row.get('ward', '')).strip()
        d_to_p02 = 0
        # Get P02 coords
        p02 = stations[(stations['line_code'].astype(str).str.strip() == 'P') & (stations['sequence'] == 2)]
        if len(p02) > 0:
            d_to_p02 = row.geometry.distance(p02.iloc[0].geometry) * 111000
        print(f"  {row['station_id']} line={lc} seq={row['sequence']}: '{name}' ward={ward} ({row.geometry.y:.5f}, {row.geometry.x:.5f}) -> {d_to_p02:.0f}m from P02")

# Check P02 Nagato-cho against all stations
print(f"\n=== P02 HUB CHECK ===")
p02 = stations[(stations['line_code'].astype(str).str.strip() == 'P') & (stations['sequence'] == 2)]
if len(p02) > 0:
    p02 = p02.iloc[0]
    print(f"  P02: '{p02['name_en']}' ({p02.geometry.y:.5f}, {p02.geometry.x:.5f}) ward={p02.get('ward','?')}")
    
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'P':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(p02.geometry) * 111000
        if d <= 300:
            print(f"  NEARBY: {other_lc} {other['station_id']}: '{other['name_en']}' ({d:.0f}m) ward={other_ward}")
