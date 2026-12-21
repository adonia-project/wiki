import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() == 'N' and str(row.get('name_en', '')).strip() == 'Sengakuji (N)':
        stations.at[idx, 'name_en'] = 'Byakudou-cho (N)'
        print(f"  N25: 'Sengakuji (N)' -> 'Byakudou-cho (N)'")

stations.to_file(path, driver='GPKG')
print("Saved")
