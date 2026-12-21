import geopandas as gpd, sys, os
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP_v2.gpkg'
gdf = gpd.read_file(path, layer='OKAMI_STATION_RIDERSHIP')

# Remove new OR stations in Miyagi Prefecture
# These are the new Nishi-Harujima (Fukushima-Shinagawa) stations with area_name in Miyagi municipalities
miyagi_municipalities = ['Setoda', 'Wadomori', 'Akune', 'Kikai', 'Shinagawa']
# Also remove Rifu which got misassigned to Adachi but is actually in Miyagi area
# We'll remove all new OR stations on the Nishi-Harujima (Fukushima-Shinagawa) line except those in Fukushima
# Keep Fukushima Line extension (all in Fukushima)

# Identify Nishi-Harujima (Fukushima-Shinagawa) stations
nishi_fs = gdf[gdf['system'] == 'OR'].copy()
# We can't tell line_name from ridership model, so use area_name
# Remove stations with area_name in Miyagi municipalities OR area_name == 'Adachi' if they're new (high index)
# Simpler: remove all OR stations with area_name in Miyagi list
before = len(gdf)
gdf_clean = gdf[~(
    (gdf['system'] == 'OR') & (gdf['area_name'].isin(miyagi_municipalities))
)].copy()
removed = before - len(gdf_clean)
print(f"Removed {removed} Miyagi OR stations from ridership model")

# Save as v3
output_path = path.replace('_v2.gpkg', '_v3.gpkg')
if os.path.exists(output_path):
    os.remove(output_path)
gdf_clean.to_file(output_path, driver='GPKG', layer='OKAMI_STATION_RIDERSHIP')
print(f"Saved to {output_path}")

# Report totals
print("\n=== Updated totals ===")
for sys in sorted(gdf_clean['system'].unique()):
    subset = gdf_clean[gdf_clean['system'] == sys]
    print(f"  {sys}: {len(subset)} stations, daily = {subset['daily_ridership'].sum():,.0f}")

# Report top 30 busiest stations
print("\n=== Top 30 busiest stations ===")
top = gdf_clean.nlargest(30, 'daily_ridership')
for _, r in top.iterrows():
    print(f"  {r['name']:<25s}  {r['system']:<10s}  {r['daily_ridership']:>12,.0f}  ({r['area_name']})")

# Identify skyscraper/business cluster candidates
print("\n=== Skyscraper / business cluster candidates ===")
# Top hubs with high ridership and n_lines >= 3
hubs = gdf_clean[gdf_clean['n_lines'] >= 3].nlargest(15, 'daily_ridership')
for _, r in hubs.iterrows():
    print(f"  {r['name']:<25s}  {r['system']:<10s}  lines={int(r['n_lines'])}  daily={r['daily_ridership']:>12,.0f}  ({r['area_name']})")
