import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg'
gdf = gpd.read_file(path, layer='OKAMI_STATION_RIDERSHIP')

print("=== Sample Metro stations ===")
metro = gdf[gdf['system'] == 'Metro'].head(10)
print(metro[['name', 'n_lines', 'daily_ridership', 'local_ridership', 'hub_bonus', 'catchment_pop', 'area_name', 'd_center_km']].to_string())

print("\n=== Sample OR stations ===")
or_s = gdf[gdf['system'] == 'OR'].head(10)
print(or_s[['name', 'n_lines', 'daily_ridership', 'local_ridership', 'hub_bonus', 'catchment_pop', 'area_name', 'd_center_km']].to_string())

print("\n=== Sample Private stations ===")
priv = gdf[gdf['system'] == 'Private'].head(10)
print(priv[['name', 'n_lines', 'daily_ridership', 'local_ridership', 'hub_bonus', 'catchment_pop', 'area_name', 'd_center_km']].to_string())

# Check formula relationship
import numpy as np
print("\n=== Formula checks ===")
for sys in ['Metro', 'OR', 'Private']:
    subset = gdf[gdf['system'] == sys]
    # Check if daily_ridership = local_ridership + hub_bonus
    diff = subset['daily_ridership'] - (subset['local_ridership'] + subset['hub_bonus'])
    print(f"{sys}: max diff = {diff.abs().max():.2f}")
    # Check relationship between local_ridership and catchment_pop
    print(f"  local/catchment ratio: {(subset['local_ridership'] / subset['catchment_pop']).describe()}")
