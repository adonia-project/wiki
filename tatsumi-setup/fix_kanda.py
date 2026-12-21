import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)

# Find Kanda station and check which ward it's in
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Kanda':
        pt = row.geometry
        for _, wrow in wards.iterrows():
            if wrow.geometry.contains(pt):
                ward = str(wrow.get('ward', '')).strip()
                print(f"Kanda station is in ward: {ward}")
                # Rename to something based on the ward or a nearby place
                # Use a real Japanese place name that's not Kanda
                # Since it's between Sumoto and Tamano, and near Okami, 
                # use a ward-appropriate name
                print(f"Renaming Kanda -> {ward}")
                stations.at[idx, 'name_en'] = ward
                break
        else:
            print("Kanda station not in any ward — renaming to Abiko")
            stations.at[idx, 'name_en'] = 'Abiko'

stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print("Saved")
