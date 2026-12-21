import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5c.gpkg'
gdf = gpd.read_file(path, layer='OR Stations')
new = gdf[gdf.index >= 287].sort_values('sequence')
print('New stations after municipality update:')
for _, r in new.iterrows():
    print(f"  {r['name_en']:<20s}  muni={r['municipality']:<20s}  pref={r['prefecture']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")
