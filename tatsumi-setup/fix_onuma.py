import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

# Rename Asahikawa (Fukukyu Fukushima Line s31) to Onuma
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    if name == 'Asahikawa' and 'Fukushima' in line:
        print(f"  {line:45s} s{seq:02d}  {name} -> Onuma")
        stations.at[idx, 'name_en'] = 'Onuma'

stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"  Saved")
