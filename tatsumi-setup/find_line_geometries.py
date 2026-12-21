import geopandas as gpd
import os, sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Find line geometry files
print("=== SEARCHING FOR LINE GEOMETRY FILES ===\n")

for root, dirs, files in os.walk(base):
    for f in files:
        if f.endswith('.gpkg') or f.endswith('.shp') or f.endswith('.geojson'):
            fpath = os.path.join(root, f)
            rel = os.path.relpath(fpath, base)
            # Skip station files
            if 'station' in f.lower():
                continue
            try:
                gdf = gpd.read_file(fpath)
                if 'geometry' in gdf.columns and len(gdf) > 0:
                    geom_type = str(gdf.geometry.geom_type.iloc[0])
                    if geom_type in ('LineString', 'MultiLineString'):
                        print(f"  {rel}")
                        print(f"    type={geom_type}  features={len(gdf)}  cols={list(gdf.columns)[:8]}")
            except:
                pass
