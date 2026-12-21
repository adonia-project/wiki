import geopandas as gpd
import sys
from shapely.geometry import LineString, Point
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

# Find Shou on all lines
print("=== SHOU STATIONS ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Shou':
        lc = str(row.get('line_code', '')).strip()
        ward = str(row.get('ward', '')).strip()
        print(f"  {row['station_id']} line={lc} seq={row['sequence']}: '{name}' ward={ward} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Get S line geometry
s_geom = lines[lines['letter code'].astype(str).str.strip() == 'S'].iloc[0].geometry

# Find Shou on T line
shou_t = stations[(stations['name_en'].str.strip() == 'Shou') & (stations['line_code'].astype(str).str.strip() == 'T')]
if len(shou_t) > 0:
    shou_t = shou_t.iloc[0]
    print(f"\n=== SHOU ON T LINE ===")
    print(f"  Coords: ({shou_t.geometry.y:.5f}, {shou_t.geometry.x:.5f})")
    print(f"  Ward: {shou_t.get('ward','?')}")
    
    # Distance from Shou to S line
    d_to_s = shou_t.geometry.distance(s_geom) * 111000
    print(f"  Distance to S line: {d_to_s:.0f}m")
    
    # Find nearest point on S line
    p1, p2 = nearest_points(s_geom, shou_t.geometry)
    print(f"  Nearest point on S line: ({p1.y:.5f}, {p1.x:.5f})")
    
    # Check S line stations around this point
    s_stations = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
    print(f"\n  S line stations near Shou:")
    for _, row in s_stations.iterrows():
        d = row.geometry.distance(shou_t.geometry) * 111000
        if d < 2000:
            print(f"    {row['station_id']} seq={row['sequence']} '{row['name_en']}' ({row.geometry.y:.5f}, {row.geometry.x:.5f}) -> {d:.0f}m from Shou")
    
    # Check what's between Byakudou-cho (S) and Nakamori (S)
    print(f"\n  Gap: S20 Byakudou-cho (S) to S22 Nakamori")
    s20 = s_stations[s_stations['sequence'] == 20].iloc[0]
    s22 = s_stations[s_stations['sequence'] == 22].iloc[0]
    s21 = s_stations[s_stations['sequence'] == 21].iloc[0]  # Zenrin
    
    d_s20_shou = s20.geometry.distance(shou_t.geometry) * 111000
    d_shou_s22 = shou_t.geometry.distance(s22.geometry) * 111000
    d_s20_s21 = s20.geometry.distance(s21.geometry) * 111000
    d_s21_s22 = s21.geometry.distance(s22.geometry) * 111000
    
    print(f"    S20 Byakudou-cho (S) -> Shou: {d_s20_shou:.0f}m")
    print(f"    Shou -> S22 Nakamori: {d_shou_s22:.0f}m")
    print(f"    S20 Byakudou-cho (S) -> S21 Zenrin: {d_s20_s21:.0f}m")
    print(f"    S21 Zenrin -> S22 Nakamori: {d_s21_s22:.0f}m")
    
    # If we add Shou as S line station and move Zenrin east:
    # Shou would be between S20 and current Zenrin position
    # Zenrin would move further east, between Shou and Nakamori
    print(f"\n  PROPOSED: Add Shou (S) + move Zenrin east")
    print(f"    S20 Byakudou-cho (S) -> Shou (S): {d_s20_shou:.0f}m")
    # If Zenrin moves to ~midpoint between Shou and Nakamori:
    mid_x = (shou_t.geometry.x + s22.geometry.x) / 2
    mid_y = (shou_t.geometry.y + s22.geometry.y) / 2
    mid_pt = Point(mid_x, mid_y)
    d_shou_mid = shou_t.geometry.distance(mid_pt) * 111000
    d_mid_s22 = mid_pt.distance(s22.geometry) * 111000
    print(f"    Shou (S) -> Zenrin (moved): ~{d_shou_mid:.0f}m")
    print(f"    Zenrin (moved) -> S22 Nakamori: ~{d_mid_s22:.0f}m")
else:
    # Check if Shou is on N line
    shou_n = stations[(stations['name_en'].str.strip() == 'Shou') & (stations['line_code'].astype(str).str.strip() == 'N')]
    if len(shou_n) > 0:
        shou_n = shou_n.iloc[0]
        print(f"\n  Shou is on N line, not T line")
        print(f"  Coords: ({shou_n.geometry.y:.5f}, {shou_n.geometry.x:.5f})")
        d_to_s = shou_n.geometry.distance(s_geom) * 111000
        print(f"  Distance to S line: {d_to_s:.0f}m")
