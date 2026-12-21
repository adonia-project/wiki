import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

z_stations = stations[stations['line_code'].astype(str).str.strip() == 'Z'].sort_values('sequence')
print(f"=== Z LINE STATIONS ({len(z_stations)}) ===")
for _, row in z_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    lat = row.geometry.y
    lon = row.geometry.x
    print(f"  {sid} seq{row['sequence']}: {name} ({ward}) ({lat:.4f}, {lon:.4f})")

# Also check R
r_stations = stations[stations['line_code'].astype(str).str.strip() == 'R']
print(f"\n=== R LINE STATIONS ({len(r_stations)}) ===")
for _, row in r_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    print(f"  {sid}: {name}")
