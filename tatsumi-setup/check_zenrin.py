import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Check Zenrin's current position
print("=== ZENRIN CHECK ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Zenrin':
        print(f"  {row['station_id']} '{name}'")
        print(f"  Coords: ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
        print(f"  Ward: {row.get('ward','?')}")
        print(f"  Seq: {row['sequence']}")

# Check S15 Omi (S) — was it moved?
print("\n=== OMI (S) CHECK ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Omi (S)':
        print(f"  {row['station_id']} '{name}'")
        print(f"  Coords: ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
        print(f"  Original was: (-16.75543, 158.25930)")

# Check S17 Byakudou-cho (S)
print("\n=== BYAKUDOU-CHO (S) CHECK ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Byakudou-cho (S)':
        print(f"  {row['station_id']} '{name}'")
        print(f"  Coords: ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
        print(f"  Original was: (-16.76224, 158.26087)")

# Check S04-S06 wards
print("\n=== ORPHAN WARD CHECK ===")
for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    if lc != 'S':
        continue
    name = str(row.get('name_en', '')).strip()
    if name in ('Kita-Tatara', 'Nishi-Tatara', 'Imaichi-Nishi'):
        ward = str(row.get('ward', '')).strip()
        print(f"  {row['station_id']} '{name}' ward={ward} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
