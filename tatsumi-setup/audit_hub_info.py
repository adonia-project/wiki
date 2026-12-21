import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Print ALL hub_info and or_interchange fields to check for stale references
print("=== ALL HUB_INFO FIELDS ===\n")
for _, row in stations.iterrows():
    hub_info = str(row.get('hub_info', '')).strip()
    if hub_info and hub_info != 'None' and hub_info != 'nan':
        name = str(row.get('name_en', '')).strip()
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:40s} s{seq:02d}  {name:30s}  hub_info={hub_info}")

print("\n=== ALL OR_INTERCHANGE FIELDS ===\n")
for _, row in stations.iterrows():
    or_ic = str(row.get('or_interchange', '')).strip()
    if or_ic and or_ic != 'None' and or_ic != 'nan':
        name = str(row.get('name_en', '')).strip()
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:40s} s{seq:02d}  {name:30s}  or_ic={or_ic}")
