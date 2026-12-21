import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP_v2.gpkg'
gdf = gpd.read_file(path, layer='OKAMI_STATION_RIDERSHIP')

print("=== Top 20 busiest stations ===")
top = gdf.nlargest(20, 'daily_ridership')
print(top[['name', 'system', 'daily_ridership', 'local_ridership', 'hub_bonus', 'catchment_pop', 'area_name']].to_string())

print("\n=== Miyagi Prefecture stations (new OR + Shinkansen) ===")
# Find stations in Miyagi area (roughly lat < -16.4 and lon < 157.5? No, that's wrong)
# Better: check area_name for Miyagi-related names
miyagi_names = ['Setoda', 'Wadomori', 'Akune', 'Kikai', 'Shinagawa', 'Miyagi']
miyagi = gdf[gdf['area_name'].isin(miyagi_names)]
print(f"Found {len(miyagi)} stations in Miyagi-related areas")
print(miyagi[['name', 'system', 'daily_ridership', 'local_ridership', 'hub_bonus', 'catchment_pop', 'area_name']].to_string())

print("\n=== All Shinkansen stations ===")
shink = gdf[gdf['system'] == 'Shinkansen']
print(shink[['name', 'daily_ridership', 'catchment_pop', 'area_name']].to_string())
