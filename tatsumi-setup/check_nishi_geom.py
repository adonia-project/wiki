import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
gdf = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
new = gdf[gdf['line_name'] == 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)'].sort_values('sequence')
print(f'Nishi-Harujima (Fukushima-Shinagawa): {len(new)} stations')
print(f'All valid geometry: {new.geometry.notna().all()}')
print(f'Bounds: {new.total_bounds}')
print('Stations:')
for _, r in new.iterrows():
    print(f"  seq={int(r['sequence']):>2}  {r['name_en']:<20s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")
