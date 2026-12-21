import geopandas as gpd, json, sys, math
from shapely.geometry import LineString, Point
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load line geometries
line_geoms = {}
gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
for _, row in gdf.iterrows():
    line_geoms[f'Metro {row["letter code"]}'] = ('Metro', row.geometry)
gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')
for _, row in gdf.iterrows():
    line_geoms[f'Private {row["line_name"]}'] = ('Private', row.geometry)
gdf = gpd.read_file(f'{base}\\OR Railways\\Okami City Netwrok.gpkg', layer='Okami City Netwrok')
for _, row in gdf.iterrows():
    line_geoms[f'OR {row["Line Name"]}'] = ('OR', row.geometry)

# Load stations
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    sdata = json.load(f)

all_stations = []
for line_code, stations in sdata['metro'].items():
    for s in stations:
        s['system'] = 'Metro'; s['line_code'] = line_code; s['line_name'] = f'Metro {line_code}'
        all_stations.append(s)
for line_name, line_data in sdata['or'].items():
    for s in line_data['stations']:
        s['system'] = 'OR'; s['line_code'] = line_data.get('code', ''); s['line_name'] = line_name
        all_stations.append(s)
for line_name, line_data in sdata['private'].items():
    for s in line_data['stations']:
        s['system'] = 'Private'; s['line_code'] = line_data.get('code', ''); s['line_name'] = line_name
        all_stations.append(s)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

# Check: for each airport junction, what are the nearest stations?
airport_junctions = [
    # OR Main <-> OR Tokuyama Hirao Airport Line
    {'lat': -16.8435, 'lon': 158.7174, 'line1': 'OR OR Main Line', 'line2': 'OR OR Tokuyama Hirao Airport Line', 'desc': 'OR Main -> TA airport'},
    # OR Nishi-Harujima <-> OR Fukushima Airport Line
    {'lat': -17.1375, 'lon': 157.7706, 'line1': 'OR OR Nishi-Harujima Main Line', 'line2': 'OR OR Fukushima Airport Line', 'desc': 'Nishi-Harujima -> Fukushima Airport'},
    # Metro I <-> OR Okami-Tobu
    {'lat': -16.6664, 'lon': 158.2480, 'line1': 'Metro I', 'line2': 'OR OR Okami-Tobu Line', 'desc': 'Imaichi -> Okami-Tobu'},
]

# For each junction, find the nearest stations on each line
for j in airport_junctions:
    print(f"\n=== {j['desc']} ===")
    print(f"  Junction at {j['lat']:.4f}, {j['lon']:.4f}")
    print(f"  Lines: {j['line1']} <-> {j['line2']}")

    # Find nearest stations on line1
    for line_label in [j['line1'], j['line2']]:
        # Match stations to this line
        # line_label could be "Metro I" or "OR OR Main Line" etc.
        candidates = []
        for s in all_stations:
            if s.get('lat') is None:
                continue
            # Match line
            s_label = f"{s['system']} {s['line_name']}"
            s_short = f"{s['system']} {s.get('line_code', '')}"
            if line_label == s_label or line_label == s_short or line_label in s_label or s_label in line_label:
                d = haversine(s['lat'], s['lon'], j['lat'], j['lon'])
                candidates.append((d, s))

        candidates.sort(key=lambda x: x[0])
        print(f"\n  Nearest stations on '{line_label}':")
        for d, s in candidates[:3]:
            print(f"    {d:.2f} km: {s['name_en']} (seq {s['sequence']}) -- {s['system']} {s['line_code']} {s['line_name']}")

# Also check: what line names are in the station data vs the geometry data?
print("\n\n=== LINE NAME MISMATCH CHECK ===")
print("\nGeometry line names:")
for name in sorted(line_geoms.keys()):
    print(f"  {name}")

print("\nStation line names (unique):")
station_lines = set()
for s in all_stations:
    station_lines.add(f"{s['system']} {s['line_name']}")
for name in sorted(station_lines):
    print(f"  {name}")
