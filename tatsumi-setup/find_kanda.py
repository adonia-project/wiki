import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Find Kanda station
print("=== FINDING KANDA STATION ===\n")
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Kanda':
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        print(f"  {line:45s} s{seq:02d}  {name}  ({pt.x:.4f}, {pt.y:.4f})")
        
        # Find nearest municipality
        min_d = 999
        nearest_mun = ''
        for _, orow in or_stations.iterrows():
            d = dist_km(pt, orow.geometry)
            if d < min_d:
                min_d = d
                nearest_mun = str(orow.get('municipality', '')).strip()
        print(f"  Nearest municipality: {nearest_mun} ({min_d:.1f}km)")
        
        # Show surrounding stations on the same line
        print(f"  Surrounding stations on {line}:")
        for idx2, row2 in stations.iterrows():
            line2 = str(row2.get('line_name', '')).strip()
            if line2 != line:
                continue
            seq2 = int(row2.get('sequence', 0))
            name2 = str(row2.get('name_en', '')).strip()
            if abs(seq2 - seq) <= 2:
                print(f"    s{seq2:02d}  {name2}")
