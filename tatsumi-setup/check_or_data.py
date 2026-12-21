import geopandas as gpd
import sys, os
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Check existing rail data
files_to_check = [
    ('Train Lines.gpkg', 'Train Lines.gpkg'),
    ('SHIT.gpkg', 'SHIT.gpkg'),
    ('Shinkansen Stations.gpkg', 'Shinkansen Stations.gpkg'),
    ('Harujima Shinkansen Stations Snapped.gpkg', 'Harujima Shinkansen Stations Snapped.gpkg'),
    ('01.gpkg', '01.gpkg'),
    ('Metro Lines.gpkg', 'Metro Lines.gpkg'),
]

for name, fname in files_to_check:
    path = os.path.join(base, fname)
    if os.path.exists(path):
        try:
            gdf = gpd.read_file(path)
            print(f"\n=== {fname} ===")
            print(f"  Rows: {len(gdf)}")
            print(f"  Columns: {gdf.columns.tolist()}")
            print(f"  CRS: {gdf.crs}")
            print(f"  Bounds: {gdf.total_bounds}")
            for _, row in gdf.head(5).iterrows():
                fields = {k: str(v)[:60] for k, v in row.items() if k != 'geometry'}
                print(f"  {fields}")
        except Exception as e:
            print(f"\n=== {fname} === ERROR: {e}")

# Also check the Non OR Railways directory
nor_dir = os.path.join(base, 'Non OR Railways of Okaiken')
nor_files = [f for f in os.listdir(nor_dir) if f.endswith('.gpkg') and 'METRO' not in f.upper() and 'WARDS' not in f.upper()]
print(f"\n=== Non OR Railways directory (non-metro GPKGs) ===")
for f in nor_files:
    path = os.path.join(nor_dir, f)
    try:
        gdf = gpd.read_file(path)
        print(f"\n  {f}: {len(gdf)} rows, columns: {gdf.columns.tolist()}")
        for _, row in gdf.head(3).iterrows():
            fields = {k: str(v)[:60] for k, v in row.items() if k != 'geometry'}
            print(f"    {fields}")
    except Exception as e:
        print(f"\n  {f}: ERROR: {e}")

# Read prefecture data for geography
print("\n\n=== PREFECTURES NEAR OKAMI ===")
pref_dir = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\OKAIKEN PREFECTURES'
pref_files = sorted([f for f in os.listdir(pref_dir) if f.endswith('.gpkg')])
for f in pref_files:
    path = os.path.join(pref_dir, f)
    gdf = gpd.read_file(path)
    for _, row in gdf.iterrows():
        name = str(row.get('Prefecture_Name', ''))
        iso = str(row.get('Okaiken_Prefectures_Table_ISO', ''))
        region = str(row.get('Okaiken_Prefectures_Table_Region', ''))
        island = str(row.get('Okaiken_Prefectures_Table_Major_Island', ''))
        capital = str(row.get('Okaiken_Prefectures_Table_Capital', ''))
        bounds = row.geometry.bounds if row.geometry else None
        print(f"  {iso:6s} {name:30s}  region={region:20s}  island={island:15s}  capital={capital:20s}  bounds=({bounds[0]:.1f},{bounds[1]:.1f})-({bounds[2]:.1f},{bounds[3]:.1f})" if bounds else "")

# Read Harujima Shinkansen table for line names
csv_path = os.path.join(base, 'Harujima Shinkansen Table.csv')
if os.path.exists(csv_path):
    import csv
    print("\n=== SHINKANSEN TABLE ===")
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            print(f"  {dict(row)}")
