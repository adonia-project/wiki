import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP_v5.gpkg'
gdf = gpd.read_file(path, layer='OKAMI_STATION_RIDERSHIP')

# Find Tama Center
tama = gdf[gdf['name'].str.contains('Tama', case=False, na=False)]
print("=== All Tama-related stations ===")
print(tama[['name', 'system', 'n_lines', 'daily_ridership', 'local_ridership', 'hub_bonus', 'area_name']].to_string())

# Combined
print("\n=== Tama Center combined ===")
tc = gdf[gdf['name'] == 'Tama Center']
print(f"Records: {len(tc)}")
print(f"Systems: {tc['system'].tolist()}")
print(f"Lines: {tc['n_lines'].tolist()}")
print(f"Combined daily: {tc['daily_ridership'].sum():,.0f}")
print(f"Hub bonus: {tc['hub_bonus'].tolist()}")

# Check what n_lines Tama Center has
print(f"\nn_lines per record: {tc['n_lines'].tolist()}")
print(f"Hub bonus per record: {tc['hub_bonus'].tolist()}")
