import geopandas as gpd, sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\Okami City Netwrok.gpkg'

# Check layers via sqlite
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute("SELECT table_name FROM gpkg_contents WHERE data_type='features'")
layers = [r[0] for r in cur.fetchall()]
print(f"Layers: {layers}")
conn.close()

for layer in layers:
    gdf = gpd.read_file(path, layer=layer)
    print(f"\n=== {layer}: {len(gdf)} rows ===")
    print(f"Columns: {gdf.columns.tolist()}")
    if 'line_name' in gdf.columns:
        for ln in sorted(gdf['line_name'].dropna().unique()):
            subset = gdf[gdf['line_name'] == ln].sort_values('sequence', errors='ignore')
            names = subset.get('name_en', subset.get('name', pd.Series(dtype=str)))
            blank_count = names.isna().sum() + (names == '').sum() if hasattr(names, 'isna') else 0
            print(f"  {ln}: {len(subset)} stations, {blank_count} blank")
            for _, r in subset.iterrows():
                name = r.get('name_en', r.get('name', ''))
                if name is None or str(name).strip() == '' or str(name) == 'nan':
                    name = '<BLANK>'
                seq = r.get('sequence', '?')
                print(f"    seq={seq}  {str(name):<30s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")
    else:
        for _, r in gdf.head(10).iterrows():
            print(f"  {r.to_dict()}")
