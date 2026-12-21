import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() == 'S' and str(row.get('name_en', '')).strip() == 'Nishi-Tatara':
        stations.at[idx, 'name_en'] = 'Sogo-taiikukan-mae'
        stations.at[idx, 'name_jp'] = '総合体育館前'
        print(f"  S05: 'Nishi-Tatara' -> 'Sogo-taiikukan-mae' (総合体育館前)")

stations.to_file(path, driver='GPKG')
print("Saved")
