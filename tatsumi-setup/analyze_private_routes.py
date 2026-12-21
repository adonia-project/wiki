import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# Load OR stations
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

# Load Metro stations
metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_stations = gpd.read_file(metro_path)

# Load wards
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Find the metro connection points mentioned in the wiki
print("=== METRO CONNECTION POINTS FOR PRIVATE RAILWAYS ===\n")

# Key metro stations from the wiki
metro_hubs = {
    'M19 Otemachi': None,
    'M20 Okami Chuo': None,  # "Okami Central" in wiki
    'M16 Sakaemachi': None,
    'M28 Tamade': None,
    'C14 Nagata-Okazaki': None,
}

# Find these stations in the metro data
for _, row in metro_stations.iterrows():
    name = str(row.get('Name', '')).strip()
    line = str(row.get('Line', '')).strip() if 'Line' in row else ''
    station_id = str(row.get('station_id', '')).strip() if 'station_id' in row else ''
    
    # Print all columns for first few rows to understand the data
    break

# Show metro station columns
print(f"  Metro columns: {list(metro_stations.columns)}")
print(f"  Metro stations: {len(metro_stations)}")

# Find the connection stations
print("\n=== KEY METRO STATIONS (from wiki) ===\n")
for _, row in metro_stations.iterrows():
    name = str(row.get('Name', '')).strip()
    # Try to find Otemachi, Sakaemachi, Tamade, Okami Central/Chuo, Nagata-Okazaki
    if any(x in name for x in ['Otemachi', 'Sakaemachi', 'Tamade', 'Central', 'Chuo', 'Nagata']):
        line = str(row.get('Line', '')).strip() if 'Line' in row else ''
        sid = str(row.get('station_id', '')).strip() if 'station_id' in row else ''
        pt = row.geometry
        print(f"  {name:30s}  line={line:20s}  id={sid:10s}  ({pt.x:.4f}, {pt.y:.4f})")

# Show all metro stations to find the right ones
print("\n=== ALL METRO STATIONS (first 30) ===\n")
for idx, row in metro_stations.head(30).iterrows():
    name = str(row.get('Name', '')).strip()
    cols = {c: str(row.get(c, '')).strip() for c in metro_stations.columns if c != 'geometry'}
    print(f"  {name:30s}  {cols}")

# Now show the prefecture cities and their OR line connections
print("\n=== PREFECTURE CITIES AND OR LINE CONNECTIONS ===\n")

from collections import defaultdict
pref_cities = defaultdict(lambda: defaultdict(list))
for _, row in or_stations.iterrows():
    pref = str(row.get('prefecture', '')).strip()
    mun = str(row.get('municipality', '')).strip()
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    pt = row.geometry
    pref_cities[pref][mun].append((name, line, pt))

for pref in sorted(pref_cities.keys()):
    if pref == 'Okami Metropolis':
        continue
    cities = pref_cities[pref]
    print(f"\n  {pref}:")
    for city in sorted(cities.keys()):
        stations = cities[city]
        lines = set(s[1] for s in stations)
        first_pt = stations[0][2]
        # Distance from Okami Chuo
        okami_chuo_pt = None
        for _, row in or_stations.iterrows():
            if str(row.get('name_en', '')).strip() == 'Okami Chuo':
                okami_chuo_pt = row.geometry
                break
        d = dist_km(first_pt, okami_chuo_pt) if okami_chuo_pt else 0
        print(f"    {city:20s}  {d:5.1f}km from Okami  lines: {', '.join(sorted(lines))}")
        for sname, sline, spt in stations:
            print(f"      -> {sname:25s}  ({sline})")

# Show the OR line routes as corridors
print("\n=== OR LINE CORRIDORS (for private railway planning) ===\n")
line_routes = defaultdict(list)
for _, row in or_stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    mun = str(row.get('municipality', '')).strip()
    pref = str(row.get('prefecture', '')).strip()
    line_routes[line].append((seq, name, mun, pref))

for line in sorted(line_routes.keys()):
    stations = sorted(line_routes[line])
    if len(stations) < 2:
        continue
    # Find where the line crosses prefecture boundaries
    prefs = []
    for s in stations:
        if s[3] not in prefs:
            prefs.append(s[3])
    print(f"  {line}")
    print(f"    Prefectures: {' -> '.join(prefs)}")
    # Show first and last few stations
    if len(stations) <= 8:
        for s in stations:
            print(f"      s{s[0]:02d} {s[1]:25s}  {s[2]:20s}  {s[3]}")
    else:
        for s in stations[:3]:
            print(f"      s{s[0]:02d} {s[1]:25s}  {s[2]:20s}  {s[3]}")
        print(f"      ... ({len(stations)-6} more stations) ...")
        for s in stations[-3:]:
            print(f"      s{s[0]:02d} {s[1]:25s}  {s[2]:20s}  {s[3]}")
    print()
