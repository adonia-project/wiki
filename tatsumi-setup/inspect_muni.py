import geopandas as gpd, sys, os, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

muni_dir = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\00_MUNI FINAL'

for iso in ['OK-04', 'OK-06']:
    path = os.path.join(muni_dir, f'{iso}.gpkg')
    print(f"\n=== {iso} ===")
    try:
        conn = sqlite3.connect(path)
        cur = conn.cursor()
        cur.execute("SELECT table_name FROM gpkg_contents WHERE data_type='features'")
        layers = [r[0] for r in cur.fetchall()]
        print(f"Layers: {layers}")
        conn.close()
        gdf = gpd.read_file(path, layer=layers[0])
        print(f"Rows: {len(gdf)}")
        print(f"Columns: {gdf.columns.tolist()}")
        print(f"CRS: {gdf.crs}")
        print("Sample municipalities:")
        for _, r in gdf.head(10).iterrows():
            print(f"  {r.to_dict()}")
    except Exception as e:
        print(f"Error: {e}")
