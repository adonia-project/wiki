import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways'
gdf = gpd.read_file(base + r'\OR Stations v5c.gpkg', layer='OR Stations')
fuku = gdf[gdf['name_en'] == 'Fukushima']
print(f"Stations named Fukushima: {len(fuku)}")
for _, r in fuku.iterrows():
    print(f"  line={r['line_name']:<45s} seq={int(r['sequence']):>2}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  muni={r['municipality']}")

# Check Nishi-Harujima (Fukushima-Shinagawa) sequence
print("\nNishi-Harujima (Fukushima-Shinagawa):")
nishi = gdf[gdf['line_name'] == 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)'].sort_values('sequence')
for _, r in nishi.iterrows():
    print(f"  seq={int(r['sequence']):>2}  {r['name_en']:<20s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  muni={r['municipality']}")

# Check Fukushima Line extension
print("\nFukushima Line extension (seq >= 24):")
fuku_line = gdf[(gdf['line_name'] == 'OR Fukushima Line') & (gdf['sequence'] >= 24)].sort_values('sequence')
for _, r in fuku_line.iterrows():
    print(f"  seq={int(r['sequence']):>2}  {r['name_en']:<20s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  muni={r['municipality']}")
