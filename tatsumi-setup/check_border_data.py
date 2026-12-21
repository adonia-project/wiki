import geopandas as gpd
import sys, os
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'

# Check prefectures file
pref_dir = os.path.join(base, 'OKAIKEN PREFECTURES')
files = [f for f in os.listdir(pref_dir) if f.endswith('.gpkg')]
print(f"Prefecture files: {len(files)}")
if files:
    gdf = gpd.read_file(os.path.join(pref_dir, files[0]))
    print(f"  Columns: {gdf.columns.tolist()}")
    print(f"  Rows: {len(gdf)}")
    print(f"  CRS: {gdf.crs}")
    print(f"  Bounds: {gdf.total_bounds}")
    for _, row in gdf.head(3).iterrows():
        print(f"  {dict((k, str(v)[:50]) for k, v in row.items() if k != 'geometry')}")

# Check municipal borders
muni_dir = os.path.join(base, 'MUNICIPAL BORDERS BASE')
muni_files = [f for f in os.listdir(muni_dir) if f.endswith('.gpkg')]
print(f"\nMunicipal border files: {len(muni_files)}")
if muni_files:
    gdf = gpd.read_file(os.path.join(muni_dir, muni_files[0]))
    print(f"  Columns: {gdf.columns.tolist()}")
    print(f"  Rows: {len(gdf)}")
    print(f"  CRS: {gdf.crs}")
    print(f"  Bounds: {gdf.total_bounds}")

# Check 00_MUNI FINAL
muni_final = os.path.join(base, '00_MUNI FINAL')
muni_final_files = [f for f in os.listdir(muni_final) if f.endswith('.gpkg')]
print(f"\nMUNI FINAL files: {len(muni_final_files)}")
if muni_final_files:
    gdf = gpd.read_file(os.path.join(muni_final, muni_final_files[0]))
    print(f"  Columns: {gdf.columns.tolist()}")
    print(f"  Rows: {len(gdf)}")
    print(f"  CRS: {gdf.crs}")
    print(f"  Bounds: {gdf.total_bounds}")
    for _, row in gdf.head(3).iterrows():
        print(f"  {dict((k, str(v)[:50]) for k, v in row.items() if k != 'geometry')}")

# Check Okaiken.geojson
okaiken_path = os.path.join(base, 'Okaiken.geojson')
if os.path.exists(okaiken_path):
    gdf = gpd.read_file(okaiken_path)
    print(f"\nOkaiken.geojson:")
    print(f"  Columns: {gdf.columns.tolist()}")
    print(f"  Rows: {len(gdf)}")
    print(f"  CRS: {gdf.crs}")
    print(f"  Bounds: {gdf.total_bounds}")
