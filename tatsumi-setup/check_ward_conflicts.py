import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)

# Get all ward names
ward_names = set(str(w.get('ward', '')).strip().lower() for _, w in wards.iterrows() if str(w.get('ward', '')).strip())
print(f"Okami wards: {sorted(ward_names)}")

# Check for station names that match ward names
print("\n=== STATIONS NAMED AFTER WARDS ===\n")
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip().lower()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    for ward in ward_names:
        if name == ward or name.startswith(ward + '-') or name == ward.replace('-', ''):
            print(f"  {line:45s} s{seq:02d}  {row.get('name_en', '').strip():25s}  matches ward '{ward}'")
