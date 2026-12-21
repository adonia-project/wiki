import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
for _, row in stations.iterrows():
    if row.geometry.x > 158.38:
        print(f"{row['name_en']} ({row['name_jp']}) - line {row['line_code']} - ({row.geometry.x:.3f}, {row.geometry.y:.3f})")
