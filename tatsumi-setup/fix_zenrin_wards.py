import geopandas as gpd
import sys
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

stations = gpd.read_file(path)
wards = gpd.read_file(wards_path)

# Fix 1: Move Zenrin back to original position
print("=== FIX ZENRIN POSITION ===")
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Zenrin':
        old_y, old_x = row.geometry.y, row.geometry.x
        stations.at[idx, 'geometry'] = Point(158.26507, -16.76290)
        print(f"  Zenrin: ({old_y:.5f}, {old_x:.5f}) -> (-16.76290, 158.26507)")

# Fix 2: Assign wards to S04, S05, S06
print("\n=== FIX WARDS ===")
for idx, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    if lc != 'S':
        continue
    ward = str(row.get('ward', '')).strip()
    name = str(row.get('name_en', '')).strip()
    if ward in ('None', '', 'nan'):
        pt = row.geometry
        for _, wrow in wards.iterrows():
            if pt.within(wrow.geometry) or pt.touches(wrow.geometry):
                stations.at[idx, 'ward'] = wrow['ward']
                print(f"  {row['station_id']} '{name}': ward -> {wrow['ward']}")
                break
        else:
            print(f"  {row['station_id']} '{name}': NO WARD MATCH FOUND at ({pt.y:.5f}, {pt.x:.5f})")

# Print final S line
print("\n=== FINAL S LINE ===")
s_final = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
for _, row in s_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing — 6-car train (120m)
print(f"\n=== SPACING (6-car train, 120m) ===")
s_coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in s_final.iterrows()]
all_ok = True
for i in range(len(s_coords)-1):
    dx = s_coords[i+1][0] - s_coords[i][0]
    dy = s_coords[i+1][1] - s_coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    gap = dist_m - 120  # space between platform ends for 6-car train
    if dist_m < 300:
        all_ok = False
        print(f"  TOO CLOSE: {s_coords[i][3]} {s_coords[i][2]} -> {s_coords[i+1][3]} {s_coords[i+1][2]} ({dist_m:.0f}m, {gap:.0f}m between platforms)")
    elif dist_m > 4000:
        all_ok = False
        print(f"  TOO FAR: {s_coords[i][3]} {s_coords[i][2]} -> {s_coords[i+1][3]} {s_coords[i+1][2]} ({dist_m:.0f}m)")
if all_ok:
    print("  All spacing OK for 6-car trains (300m+ between stations)")

stations.to_file(path, driver='GPKG')
print("\nSaved")
