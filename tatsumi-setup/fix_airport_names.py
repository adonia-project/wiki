import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

for idx, row in stations.iterrows():
    sid = str(row.get('station_id', ''))
    name_en = str(row.get('name_en', ''))
    if sid == 'R01':
        stations.at[idx, 'name_en'] = 'Okami-Tobu Airport (Terminal 1)'
        stations.at[idx, 'name_jp'] = '岡見東部空港（第1ターミナル）'
        print(f"Fixed R01: {stations.at[idx, 'name_en']}")
    elif 'Terminal 2' in name_en or 'I13' in sid:
        stations.at[idx, 'name_en'] = 'Okami-Tobu Airport (Terminal 2)'
        stations.at[idx, 'name_jp'] = '岡見東部空港（第2ターミナル）'
        print(f"Fixed I13: {stations.at[idx, 'name_en']}")

stations.to_file(path, driver='GPKG')
print("Saved")
