import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Find all Okami stations (not Okami Chuo)
print("=== ALL OKAMI STATIONS ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name.lower() == 'okami' or name == 'Okami':
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        muni = str(row.get('municipality', '')).strip() if 'municipality' in row else ''
        print(f"  {line:40s} s{seq:02d}  {name:20s}  ({pt.x:.4f}, {pt.y:.4f})  muni={muni}")

# Load ward data
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)
print(f"\n=== OKAMI WARDS ===\n")
for _, row in wards.iterrows():
    ward = str(row.get('ward', '')).strip()
    print(f"  {ward:20s}  ({row.geometry.centroid.x:.4f}, {row.geometry.centroid.y:.4f})")

# Find which ward each Okami station sits in
print(f"\n=== OKAMI STATION -> WARD ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name.lower() == 'okami':
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        for _, wrow in wards.iterrows():
            if wrow.geometry.contains(pt):
                ward = str(wrow.get('ward', '')).strip()
                print(f"  {line:40s} s{seq:02d}  Okami  -> ward: {ward}")
                break
        else:
            # Find nearest ward
            best_d = 999
            best_ward = ''
            for _, wrow in wards.iterrows():
                d = pt.distance(wrow.geometry)
                if d < best_d:
                    best_d = d
                    best_ward = str(wrow.get('ward', '')).strip()
            print(f"  {line:40s} s{seq:02d}  Okami  -> nearest ward: {best_ward} (dist={best_d:.4f})")
