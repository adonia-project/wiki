import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

print("=== CURRENT S LINE ===")
s_stations = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
for _, row in s_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check if any S line stations have suspiciously similar coordinates
print(f"\n=== COORDINATE DUPLICATES ===")
coords_map = {}
for _, row in s_stations.iterrows():
    key = (round(row.geometry.y, 4), round(row.geometry.x, 4))
    if key not in coords_map:
        coords_map[key] = []
    coords_map[key].append(f"{row['station_id']} {row['name_en']}")

for key, names in coords_map.items():
    if len(names) > 1:
        print(f"  ({key[0]:.5f}, {key[1]:.5f}): {names}")

# Also check for Kashi coordinates appearing on S line
print(f"\n=== ANY S STATIONS NEAR KASHI? ===")
kashi = stations[(stations['name_en'].str.strip() == 'Kashi') & (stations['line_code'].astype(str).str.strip() == 'S')]
if len(kashi) > 0:
    kashi = kashi.iloc[0]
    print(f"  S Kashi: ({kashi.geometry.y:.5f}, {kashi.geometry.x:.5f})")
    for _, row in s_stations.iterrows():
        d = row.geometry.distance(kashi.geometry) * 111000
        if d < 500:
            print(f"  {row['station_id']} {row['name_en']} at {d:.0f}m from Kashi")

# Compare with expected positions from the last known good state
print(f"\n=== EXPECTED VS ACTUAL ===")
expected = {
    'S14': ('Aoyama Yagura (S)', -16.73433, 158.24400),
    'S21': ('Shou (S)', -16.76308, 158.26825),
    'S22': ('Zenrin', -16.76628, 158.28196),
    'S23': ('Nakamori', -16.76700, 158.28646),
    'S26': ('Dai', -16.81314, 158.33074),
}
for sid, (name, exp_y, exp_x) in expected.items():
    actual = s_stations[s_stations['station_id'].astype(str).str.strip() == sid]
    if len(actual) > 0:
        actual = actual.iloc[0]
        dy = actual.geometry.y - exp_y
        dx = actual.geometry.x - exp_x
        moved = abs(dy) > 0.001 or abs(dx) > 0.001
        print(f"  {sid} '{actual['name_en']}': expected ({exp_y:.5f}, {exp_x:.5f}), actual ({actual.geometry.y:.5f}, {actual.geometry.x:.5f}) {'*** MOVED ***' if moved else 'OK'}")
    else:
        print(f"  {sid} '{name}': NOT FOUND")
