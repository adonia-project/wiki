import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

i_line = lines[lines['letter code'].astype(str).str.strip() == 'I'].iloc[0]
i_geom = i_line.geometry

i_stations = stations[stations['line_code'].astype(str).str.strip() == 'I'].sort_values('sequence')
print(f"=== IMAICHI LINE (I) — {len(i_stations)} stations ===\n")
for _, row in i_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    lat = row.geometry.y
    lon = row.geometry.x
    seq = row['sequence']
    seq_str = f"{int(seq):2d}" if seq == seq else "??"
    print(f"  {sid:6s}  seq{seq_str}  {name:50s}  {ward:15s}  ({lat:.5f}, {lon:.5f})")

# Check line geometry endpoints
coords = list(i_geom.coords)
print(f"\n=== I LINE GEOMETRY ===")
print(f"  Start: ({coords[0][1]:.5f}, {coords[0][0]:.5f})")
print(f"  End:   ({coords[-1][1]:.5f}, {coords[-1][0]:.5f})")
print(f"  Points: {len(coords)}")

# Find which end is the airport
from shapely.geometry import Point
airport_stations = i_stations[i_stations['name_en'].str.contains('Airport', case=False, na=False)]
print(f"\n=== AIRPORT STATIONS ON I LINE ===")
for _, row in airport_stations.iterrows():
    print(f"  {row['station_id']} '{row['name_en']}' seq={row['sequence']} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
    d_start = row.geometry.distance(Point(coords[0][0], coords[0][1])) * 111000
    d_end = row.geometry.distance(Point(coords[-1][0], coords[-1][1])) * 111000
    print(f"    Distance to line start: {d_start:.0f}m")
    print(f"    Distance to line end:   {d_end:.0f}m")

# Find National Diet stations
print(f"\n=== NATIONAL DIET STATIONS ===")
for _, row in i_stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Diet' in name or 'National' in name:
        print(f"  {row['station_id']} '{name}' seq={row['sequence']} ward={row.get('ward','?')} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check for duplicates
print(f"\n=== DUPLICATES ===")
dups = i_stations[i_stations.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")
