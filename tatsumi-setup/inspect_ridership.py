import geopandas as gpd, sys, sqlite3, os
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Ridership model
ridership_path = base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg'
print("=== RIDERSHIP MODEL ===")
conn = sqlite3.connect(ridership_path)
cur = conn.cursor()
cur.execute("SELECT table_name FROM gpkg_contents WHERE data_type='features'")
layers = [r[0] for r in cur.fetchall()]
conn.close()
print(f"Layers: {layers}")
for layer in layers:
    gdf = gpd.read_file(ridership_path, layer=layer)
    print(f"\nLayer: {layer}, rows: {len(gdf)}")
    print(f"Columns: {gdf.columns.tolist()}")
    print(f"CRS: {gdf.crs}")
    print(f"Unique systems: {sorted(gdf['system'].unique()) if 'system' in gdf.columns else 'N/A'}")
    if 'system' in gdf.columns:
        for sys in sorted(gdf['system'].unique()):
            subset = gdf[gdf['system'] == sys]
            print(f"  {sys}: {len(subset)} stations, total daily_ridership = {subset['daily_ridership'].sum():,.0f}")

# Shinkansen stations
shink_path = base + r'\Shinkansen Stations.gpkg'
print("\n=== SHINKANSEN STATIONS ===")
conn = sqlite3.connect(shink_path)
cur = conn.cursor()
cur.execute("SELECT table_name FROM gpkg_contents WHERE data_type='features'")
layers = [r[0] for r in cur.fetchall()]
conn.close()
print(f"Layers: {layers}")
for layer in layers:
    gdf = gpd.read_file(shink_path, layer=layer)
    print(f"\nLayer: {layer}, rows: {len(gdf)}")
    print(f"Columns: {gdf.columns.tolist()}")
    print(f"CRS: {gdf.crs}")
    print("Sample stations:")
    for _, r in gdf.head(10).iterrows():
        print(f"  {r.to_dict()}")
