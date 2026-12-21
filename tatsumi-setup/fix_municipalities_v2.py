import geopandas as gpd, pandas as pd, sys, os, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

muni_dir = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\00_MUNI FINAL'
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5c.gpkg'

# Load all municipality boundaries
pref_files = [f for f in os.listdir(muni_dir) if f.startswith('OK-') and f.endswith('.gpkg')]
all_muni = []
for pf in pref_files:
    path = os.path.join(muni_dir, pf)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("SELECT table_name FROM gpkg_contents WHERE data_type='features'")
    layers = [r[0] for r in cur.fetchall()]
    conn.close()
    if layers:
        gdf = gpd.read_file(path, layer=layers[0])
        gdf['pref_file'] = pf
        all_muni.append(gdf)

muni_gdf = gpd.GeoDataFrame(pd.concat(all_muni, ignore_index=True), crs='EPSG:4326')
muni_gdf = muni_gdf[['Name', 'Prefecture_Name', 'Okaiken_Prefectures_Table_ISO', 'geometry']].copy()
print(f"Loaded {len(muni_gdf)} municipalities")

# Load OR stations
or_gdf = gpd.read_file(or_path, layer='OR Stations')
new_stations = or_gdf[or_gdf.index >= 287].copy()
print(f"New stations: {len(new_stations)}")

# Method 1: within polygon
within = gpd.sjoin(new_stations, muni_gdf, how='left', predicate='within')

# For stations not within any polygon, use nearest neighbor
missing = within[within['Name'].isna()].copy()
print(f"Stations not within any polygon: {len(missing)}")

if len(missing) > 0:
    # Find nearest municipality polygon for each missing station
    for idx, row in missing.iterrows():
        pt = row.geometry
        distances = muni_gdf.geometry.distance(pt)
        nearest_idx = distances.idxmin()
        nearest = muni_gdf.loc[nearest_idx]
        within.loc[idx, 'Name'] = nearest['Name']
        within.loc[idx, 'Prefecture_Name'] = nearest['Prefecture_Name']
        within.loc[idx, 'Okaiken_Prefectures_Table_ISO'] = nearest['Okaiken_Prefectures_Table_ISO']
        print(f"  Nearest for {row['name_en']}: {nearest['Name']} ({nearest['Prefecture_Name']})")

# Manual override for Shinagawa if still wrong
shinagawa_idx = within[within['name_en'] == 'Shinagawa'].index
if len(shinagawa_idx) > 0:
    shinagawa_muni = muni_gdf[muni_gdf['Name'] == 'Shinagawa']
    if len(shinagawa_muni) > 0:
        within.loc[shinagawa_idx, 'Name'] = 'Shinagawa'
        within.loc[shinagawa_idx, 'Prefecture_Name'] = shinagawa_muni.iloc[0]['Prefecture_Name']
        within.loc[shinagawa_idx, 'Okaiken_Prefectures_Table_ISO'] = shinagawa_muni.iloc[0]['Okaiken_Prefectures_Table_ISO']
        print(f"  Manual override: Shinagawa -> {shinagawa_muni.iloc[0]['Prefecture_Name']}")

print("\nFinal assignments:")
for _, r in within.iterrows():
    print(f"  {r['name_en']:<20s} -> {r['Name']:<20s} ({r['Prefecture_Name']}, {r['Okaiken_Prefectures_Table_ISO']})")

# Update GeoPackage
conn = sqlite3.connect(or_path)
cur = conn.cursor()

# Drop triggers
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'rtree_%'")
rtree_triggers = cur.fetchall()
rtree_trigger_sqls = {}
for t_name, t_sql in rtree_triggers:
    rtree_trigger_sqls[t_name] = t_sql
    cur.execute(f'DROP TRIGGER IF EXISTS "{t_name}"')

for _, r in within.iterrows():
    if pd.notna(r['Name']):
        cur.execute(
            'UPDATE "OR Stations" SET municipality = ?, prefecture = ?, prefecture_iso = ? WHERE fid = ?',
            (r['Name'], r['Prefecture_Name'], r['Okaiken_Prefectures_Table_ISO'], r.name)
        )

# Recreate triggers
for t_name, t_sql in rtree_trigger_sqls.items():
    cur.execute(t_sql)

conn.commit()
conn.close()
print("\nDone.")
