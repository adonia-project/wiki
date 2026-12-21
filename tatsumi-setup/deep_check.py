import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways'
gdf = gpd.read_file(base + r'\OR Stations v5c.gpkg', layer='OR Stations')

# Check all Fukushima-named stations
print("=== All Fukushima-named stations ===")
fuku = gdf[gdf['name_en'] == 'Fukushima']
for _, r in fuku.iterrows():
    print(f"  fid={r.name} line={r['line_name']:<45s} seq={int(r['sequence']):>2}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# Check all Oyodo-named stations
print("\n=== All Oyodo-named stations ===")
oyodo = gdf[gdf['name_en'] == 'Oyodo']
for _, r in oyodo.iterrows():
    print(f"  fid={r.name} line={r['line_name']:<45s} seq={int(r['sequence']):>2}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# Check all Tanakura-named stations
print("\n=== All Tanakura-named stations ===")
tana = gdf[gdf['name_en'] == 'Tanakura']
for _, r in tana.iterrows():
    print(f"  fid={r.name} line={r['line_name']:<45s} seq={int(r['sequence']):>2}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# Full Fukushima Line
print("\n=== Full Fukushima Line ===")
fuku_line = gdf[gdf['line_name'] == 'OR Fukushima Line'].sort_values('sequence')
for _, r in fuku_line.iterrows():
    print(f"  fid={r.name} seq={int(r['sequence']):>2}  {r['name_en']:<20s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  muni={r['municipality']}")

# Full Nishi-Harujima (Fukushima-Shinagawa)
print("\n=== Nishi-Harujima (Fukushima-Shinagawa) ===")
nishi = gdf[gdf['line_name'] == 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)'].sort_values('sequence')
for _, r in nishi.iterrows():
    print(f"  fid={r.name} seq={int(r['sequence']):>2}  {r['name_en']:<20s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  muni={r['municipality']}")
