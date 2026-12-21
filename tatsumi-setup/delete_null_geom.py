import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load all three
or_stations = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

for name, gdf, path, layer in [
    ('OR', or_stations, f'{base}\\OR Railways\\OR Stations v5b.gpkg', 'OR Stations'),
    ('Metro', metro_stations, f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg', None),
    ('Private', private_stations, f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', 'Private Railways Stations'),
]:
    before = len(gdf)
    null_geom = gdf[gdf.geometry.isna()]
    print(f"{name}: {before} stations, {len(null_geom)} with null geometry")
    if len(null_geom) > 0:
        for _, r in null_geom.iterrows():
            print(f"  DELETED: {r.get('name_en', '?')}  line={r.get('line_name', r.get('line_id', '?'))}")
        gdf = gdf[gdf.geometry.notna()]
        if layer:
            gdf.to_file(path, layer=layer, driver='GPKG')
        else:
            gdf.to_file(path, driver='GPKG')
        print(f"  Saved {len(gdf)} stations")
    else:
        print(f"  No null geometries — skipped")

print(f"\nDone.")
