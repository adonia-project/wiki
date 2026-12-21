import geopandas as gpd, pandas as pd, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
gdf = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
new = gdf[gdf['line_name'].isin([
    'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)',
    'OR Fukushima Line'
])].copy()
# Keep only extension stations on Fukushima Line (seq >= 24)
fuku_ext = new[(new['line_name'] == 'OR Fukushima Line') & (new['sequence'] >= 24)]
nishi = new[new['line_name'] == 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)']
combined = gpd.GeoDataFrame(
    pd.concat([fuku_ext, nishi], ignore_index=True),
    crs=gdf.crs
)
out_path = base + r'\OR Railways\NEW_STATIONS_DEBUG.gpkg'
combined.to_file(out_path, driver='GPKG')
print(f"Exported {len(combined)} new stations to {out_path}")
print("Lines:")
for ln in combined['line_name'].unique():
    print(f"  {ln}: {len(combined[combined['line_name'] == ln])}")
