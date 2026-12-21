import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5c.gpkg'
gdf = gpd.read_file(path, layer='OR Stations')

proposed = ['Hamadori', 'Omotego', 'Naraha', 'Ogoe', 'Iitate', 'Adachi', 'Setoda', 'Wadomori', 'Akune', 'Kikai', 'Tomoika', 'Tokiwa']
print("Checking proposed names against existing OR stations:")
for name in proposed:
    matches = gdf[gdf['name_en'] == name]
    if len(matches) > 0:
        print(f"  {name}: ALREADY EXISTS ({len(matches)} matches)")
        for _, r in matches.iterrows():
            print(f"    line={r['line_name']} seq={int(r['sequence'])} ({r.geometry.y:.4f}, {r.geometry.x:.4f})")
    else:
        print(f"  {name}: OK")
