import geopandas as gpd, pandas as pd, sys, os, sqlite3, math, struct
from shapely import wkb as wkb_mod
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'
ridership_path = base + r'\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg'
or_path = base + r'\Train Line Names\OR Railways\OR Stations v5c.gpkg'
shink_path = base + r'\Train Line Names\Harujima Shinkansen Stations Snapped.gpkg'
muni_dir = base + r'\00_MUNI FINAL'

# ============================================================
# 1. Load existing ridership model
# ============================================================
print("=== Loading existing ridership model ===")
ridership = gpd.read_file(ridership_path, layer='OKAMI_STATION_RIDERSHIP')
print(f"Existing rows: {len(ridership)}")
print(f"Systems: {sorted(ridership['system'].unique())}")
for sys in sorted(ridership['system'].unique()):
    subset = ridership[ridership['system'] == sys]
    print(f"  {sys}: {len(subset)} stations, daily = {subset['daily_ridership'].sum():,.0f}")

# ============================================================
# 2. Load municipality boundaries for population
# ============================================================
print("\n=== Loading municipality boundaries ===")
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
        all_muni.append(gdf[['Name', 'Prefecture_Name', 'Okaiken_Prefectures_Table_ISO', 'Okaiken_Cities_Table_Population', 'geometry']])

muni_gdf = gpd.GeoDataFrame(pd.concat(all_muni, ignore_index=True), crs='EPSG:4326')
print(f"Loaded {len(muni_gdf)} municipalities")

# ============================================================
# 3. Add new OR stations
# ============================================================
print("\n=== Adding new OR stations ===")
or_gdf = gpd.read_file(or_path, layer='OR Stations')
new_or = or_gdf[
    (or_gdf['line_name'] == 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)') |
    ((or_gdf['line_name'] == 'OR Fukushima Line') & (or_gdf['sequence'] >= 24))
].copy()
print(f"New OR stations: {len(new_or)}")

# Assign municipality via spatial join
new_or_muni = gpd.sjoin(
    new_or[['station_id', 'line_name', 'sequence', 'name_en', 'name_jp', 'is_hub', 'geometry']],
    muni_gdf,
    how='left',
    predicate='within'
)

# Manual override for Shinagawa
shinagawa_muni = muni_gdf[muni_gdf['Name'] == 'Shinagawa']
if len(shinagawa_muni) > 0:
    new_or_muni.loc[new_or_muni['name_en'] == 'Shinagawa', 'Name'] = 'Shinagawa'
    new_or_muni.loc[new_or_muni['name_en'] == 'Shinagawa', 'Prefecture_Name'] = shinagawa_muni.iloc[0]['Prefecture_Name']
    new_or_muni.loc[new_or_muni['name_en'] == 'Shinagawa', 'Okaiken_Prefectures_Table_ISO'] = shinagawa_muni.iloc[0]['Okaiken_Prefectures_Table_ISO']
    new_or_muni.loc[new_or_muni['name_en'] == 'Shinagawa', 'Okaiken_Cities_Table_Population'] = shinagawa_muni.iloc[0]['Okaiken_Cities_Table_Population']

# Count stations per municipality for catchment division
muni_counts = new_or_muni.groupby('Name').size().to_dict()

# Calculate ridership for new OR stations
new_or_rows = []
for _, r in new_or_muni.iterrows():
    muni = r['Name']
    pop = r['Okaiken_Cities_Table_Population']
    count = muni_counts.get(muni, 1)
    catchment_pop = pop / count if pd.notna(pop) else 50000
    
    # n_lines and hub bonus
    is_hub = r['is_hub']
    n_lines = 4 if is_hub else 1
    if n_lines == 1:
        hub_bonus = 0
    elif n_lines == 2:
        hub_bonus = 15000
    elif n_lines == 3:
        hub_bonus = 35000
    else:
        hub_bonus = 60000
    
    local_ridership = catchment_pop * 0.25
    daily_ridership = local_ridership + hub_bonus
    
    # distance from Okami Chuo
    # Use dist_from_chuo_km from OR data if available, else calculate
    d_center = r.get('dist_from_chuo_km', 0)
    
    new_or_rows.append({
        'name': r['name_en'],
        'system': 'OR',
        'n_lines': n_lines,
        'daily_ridership': daily_ridership,
        'local_ridership': local_ridership,
        'hub_bonus': hub_bonus,
        'catchment_pop': catchment_pop,
        'area_name': muni if pd.notna(muni) else '?',
        'd_center_km': d_center,
        'geometry': r.geometry,
    })

new_or_gdf = gpd.GeoDataFrame(new_or_rows, crs='EPSG:4326')
print(f"New OR ridership rows: {len(new_or_gdf)}")
print(f"New OR total daily ridership: {new_or_gdf['daily_ridership'].sum():,.0f}")

# ============================================================
# 4. Add Shinkansen stations (Akita to Tokuyama)
# ============================================================
print("\n=== Adding Shinkansen stations ===")
shink = gpd.read_file(shink_path)
# Select stations from Akita to Tokuyama (No. 4 to 11)
shink_subset = shink[(shink['Harujima_Shinkansen_Stations_No.'] >= 4) & 
                     (shink['Harujima_Shinkansen_Stations_No.'] <= 11)].copy()
print(f"Shinkansen Akita-Tokuyama stations: {len(shink_subset)}")

shink_rows = []
for _, r in shink_subset.iterrows():
    daily = r['Harujima_Shinkansen_Stations_Daily_Passengers']
    pop = r['Harujima_Shinkansen_Stations_Population']
    shink_rows.append({
        'name': r['Name'],
        'system': 'Shinkansen',
        'n_lines': 1,
        'daily_ridership': daily,
        'local_ridership': daily,
        'hub_bonus': 0,
        'catchment_pop': pop,
        'area_name': r['Harujima_Shinkansen_Stations_Prefecture'],
        'd_center_km': 0,
        'geometry': r.geometry,
    })

shink_gdf = gpd.GeoDataFrame(shink_rows, crs='EPSG:4326')
print(f"Shinkansen total daily ridership: {shink_gdf['daily_ridership'].sum():,.0f}")

# ============================================================
# 5. Combine and save
# ============================================================
print("\n=== Combining and saving ===")
combined = gpd.GeoDataFrame(pd.concat([ridership, new_or_gdf, shink_gdf], ignore_index=True), crs='EPSG:4326')
print(f"Total rows: {len(combined)}")
for sys in sorted(combined['system'].unique()):
    subset = combined[combined['system'] == sys]
    print(f"  {sys}: {len(subset)} stations, daily = {subset['daily_ridership'].sum():,.0f}")

# Save to new file
output_path = ridership_path.replace('.gpkg', '_v2.gpkg')
if os.path.exists(output_path):
    os.remove(output_path)
combined.to_file(output_path, driver='GPKG', layer='OKAMI_STATION_RIDERSHIP')
print(f"\nSaved to {output_path}")

# Also update the original file
if os.path.exists(ridership_path):
    os.remove(ridership_path)
combined.to_file(ridership_path, driver='GPKG', layer='OKAMI_STATION_RIDERSHIP')
print(f"Updated original {ridership_path}")

print("\nDone.")
