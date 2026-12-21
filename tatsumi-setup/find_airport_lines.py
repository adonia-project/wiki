import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

lines = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg')
for _, row in lines.iterrows():
    coords = list(row.geometry.coords)
    end = coords[-1]
    start = coords[0]
    lc = row['letter code']
    name = row['Name']
    # Show all lines with their endpoints
    print(f"{lc} ({name}): start=({start[0]:.3f},{start[1]:.3f}) end=({end[0]:.3f},{end[1]:.3f})")
