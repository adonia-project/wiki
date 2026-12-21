import geopandas as gpd, sys, os
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways'
src = base + r'\OR Stations v5b.gpkg'
dst = base + r'\OR Stations v5c.gpkg'

print(f"Reading {src}...")
gdf = gpd.read_file(src, layer='OR Stations')
print(f"Read {len(gdf)} stations")

# Remove destination if it exists
if os.path.exists(dst):
    os.remove(dst)
    print(f"Removed old {dst}")

# Write to new GeoPackage
print(f"Writing {dst}...")
gdf.to_file(dst, driver='GPKG', layer='OR Stations')
print(f"Done. Wrote {len(gdf)} stations to {dst}")

# Verify
new_gdf = gpd.read_file(dst, layer='OR Stations')
print(f"Verification: {len(new_gdf)} stations")
print(f"Lines: {sorted(new_gdf['line_name'].unique())}")
