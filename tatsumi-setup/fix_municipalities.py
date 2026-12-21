import geopandas as gpd, pandas as pd, sys, os, sqlite3, struct
from shapely import wkb as wkb_mod
sys.stdout.reconfigure(encoding='utf-8')

muni_dir = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\00_MUNI FINAL'
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5c.gpkg'
priv_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'

# ============================================================
# 1. Rename Oyodo -> Tanakura in Private Railways
# ============================================================
print("=== Private Railways: Oyodo -> Tanakura ===")
conn_priv = sqlite3.connect(priv_path)
cur_priv = conn_priv.cursor()

# Drop triggers
cur_priv.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'rtree_%'")
priv_triggers = cur_priv.fetchall()
priv_trigger_sqls = {}
for t_name, t_sql in priv_triggers:
    priv_trigger_sqls[t_name] = t_sql
    cur_priv.execute(f'DROP TRIGGER IF EXISTS "{t_name}"')

cur_priv.execute(
    'UPDATE "Private Railways Stations" SET name_en = ?, name_jp = ? WHERE name_en = "Oyodo" AND line_name = "Fukukyu Tomioka Line"',
    ('Tanakura', '田倉')
)
print(f"  Renamed Oyodo -> Tanakura")

for t_name, t_sql in priv_trigger_sqls.items():
    cur_priv.execute(t_sql)
conn_priv.commit()
conn_priv.close()

# ============================================================
# 2. Assign correct municipalities to new OR stations
# ============================================================
print("\n=== OR Stations: Assign municipalities ===")

# Load all municipality boundaries
pref_files = [f for f in os.listdir(muni_dir) if f.startswith('OK-') and f.endswith('.gpkg')]
print(f"Found {len(pref_files)} prefecture files")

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
print(f"Total municipalities loaded: {len(muni_gdf)}")

# Load OR stations
or_gdf = gpd.read_file(or_path, layer='OR Stations')

# Find new stations (fids >= 287)
new_stations = or_gdf[or_gdf.index >= 287].copy()
print(f"New stations to update: {len(new_stations)}")

# Spatial join to find municipality for each new station
# Use sjoin with contains/intersects
new_stations = gpd.sjoin(
    new_stations,
    muni_gdf[['Name', 'Prefecture_Name', 'Okaiken_Prefectures_Table_ISO', 'geometry']],
    how='left',
    predicate='within'
)

print("\nNew station municipality assignments:")
for _, r in new_stations.iterrows():
    print(f"  {r['name_en']:<20s} -> {r['Name']} ({r['Prefecture_Name']}, {r['Okaiken_Prefectures_Table_ISO']})")

# Update OR Stations GeoPackage
conn = sqlite3.connect(or_path)
cur = conn.cursor()

# Drop triggers
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'rtree_%'")
rtree_triggers = cur.fetchall()
rtree_trigger_sqls = {}
for t_name, t_sql in rtree_triggers:
    rtree_trigger_sqls[t_name] = t_sql
    cur.execute(f'DROP TRIGGER IF EXISTS "{t_name}"')

for _, r in new_stations.iterrows():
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
