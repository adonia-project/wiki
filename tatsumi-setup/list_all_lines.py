import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# OR lines
or_gdf = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
print("=== OR Lines ===")
or_lines = sorted(or_gdf['line_name'].unique())
for i, line in enumerate(or_lines):
    count = len(or_gdf[or_gdf['line_name'] == line])
    print(f"  {i+1:>2}. {line:<50s}  {count} stations")

# Private lines
priv_gdf = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
print("\n=== Private Railway Lines ===")
priv_lines = sorted(priv_gdf['line_name'].unique())
for i, line in enumerate(priv_lines):
    count = len(priv_gdf[priv_gdf['line_name'] == line])
    print(f"  {i+1:>2}. {line:<50s}  {count} stations")

# Metro lines (for reference)
metro_gdf = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
print("\n=== Metro Lines (existing codes) ===")
metro_lines = metro_gdf.groupby('line_code')['name_en'].count()
for code, count in metro_lines.items():
    print(f"  {code}: {count} stations")

print(f"\nTotal: OR {len(or_lines)} lines, Private {len(priv_lines)} lines, Metro {len(metro_lines)} lines")
