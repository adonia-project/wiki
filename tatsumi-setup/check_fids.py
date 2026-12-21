import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5c.gpkg'
gdf = gpd.read_file(path, layer='OR Stations')
print(f'Total stations: {len(gdf)}')
print(f'Index range: {gdf.index.min()} to {gdf.index.max()}')
print('\nNishi-Harujima (Fukushima-Shinagawa):')
nishi = gdf[gdf['line_name'] == 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)'].sort_values('sequence')
for _, r in nishi.iterrows():
    print(f"  fid={r.name} seq={int(r['sequence']):>2}  {r['name_en']:<20s}  muni={r['municipality']:<20s}  pref={r['prefecture']:<25s}")
print('\nFukushima Line extension (seq >= 24):')
fuku = gdf[(gdf['line_name'] == 'OR Fukushima Line') & (gdf['sequence'] >= 24)].sort_values('sequence')
for _, r in fuku.iterrows():
    print(f"  fid={r.name} seq={int(r['sequence']):>2}  {r['name_en']:<20s}  muni={r['municipality']:<20s}  pref={r['prefecture']:<25s}")
