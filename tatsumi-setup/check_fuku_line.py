import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
gdf = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
fuku = gdf[gdf['line_name'] == 'OR Fukushima Line'].sort_values('sequence')
print('OR Fukushima Line stations:')
for _, r in fuku.iterrows():
    print(f"  seq={int(r['sequence']):>2}  {r['name_en']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")
