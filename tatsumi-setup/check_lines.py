import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

lines = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg')
print("=== OKAMI METRO LINES ===")
for _, row in lines.iterrows():
    lc = row['letter code']
    name_en = row.get('name_en', 'N/A')
    name_jp = row.get('name_jp', 'N/A')
    print(f"  {lc}: {name_en} / {name_jp}")

# Also check what line codes exist in stations
stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
station_lines = sorted(stations['line_code'].astype(str).str.strip().unique())
line_lines = sorted(lines['letter code'].astype(str).str.strip().unique())
print(f"\nStation line codes: {station_lines}")
print(f"Metro line codes:   {line_lines}")
print(f"In stations but not in lines: {set(station_lines) - set(line_lines)}")
print(f"In lines but not in stations: {set(line_lines) - set(station_lines)}")
