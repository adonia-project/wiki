import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

# Rename Higashi (bare ward name) to something else
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    if name == 'Higashi' and 'Toyohama' in line:
        # This was stripped from "Higashi-da" — rename to a proper name
        print(f"  {line:45s} s{seq:02d}  {name} -> Ena")
        stations.at[idx, 'name_en'] = 'Ena'

stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print("Saved")
