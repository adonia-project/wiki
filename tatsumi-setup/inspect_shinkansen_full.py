import geopandas as gpd, sys, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Read Shinkansen stations
shink = gpd.read_file(base + r'\Shinkansen Stations.gpkg', layer='Shinkansen Stations')
print("=== Shinkansen Stations ===")
print(f"Total: {len(shink)}")
for _, r in shink.iterrows():
    print(f"  {r['Name']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# Read snapped Shinkansen stations
shink_snap = gpd.read_file(base + r'\Harujima Shinkansen Stations Snapped.gpkg')
print("\n=== Snapped Shinkansen Stations ===")
print(f"Total: {len(shink_snap)}")
print(f"Columns: {shink_snap.columns.tolist()}")
for _, r in shink_snap.head(20).iterrows():
    print(f"  {r.to_dict()}")

# Read Shinkansen table CSV
csv_path = base + r'\Harujima Shinkansen Table.csv'
if __import__('os').path.exists(csv_path):
    df = pd.read_csv(csv_path)
    print("\n=== Shinkansen Table CSV ===")
    print(df.head(20).to_string())
