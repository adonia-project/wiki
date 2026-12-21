import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Show the Tokuyama Hirao Airport Line station
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    if 'Tokuyama Hirao' in line or 'Airport' in line:
        print(f"  idx={idx}  line={line}  seq={row.get('sequence')}  name={row.get('name_en')}  ({row.geometry.x:.4f}, {row.geometry.y:.4f})")
        print(f"  All fields: {dict(row)}")
