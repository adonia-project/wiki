import geopandas as gpd, json, sys, math
from shapely.geometry import LineString, Point
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load line geometries
line_geoms = {}
gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
for _, row in gdf.iterrows():
    line_geoms[f'Metro|{row["Name"]}'] = row.geometry
gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')
for _, row in gdf.iterrows():
    line_geoms[f'Private|{row["line_name"]}'] = row.geometry
gdf = gpd.read_file(f'{base}\\OR Railways\\Okami City Netwrok.gpkg', layer='Okami City Netwrok')
for _, row in gdf.iterrows():
    line_geoms[f'OR|{row["Line Name"]}'] = row.geometry

# Load stations
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    sdata = json.load(f)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

# Build station lookup by line
stations_by_line = {}
for line_name, line_data in sdata['or'].items():
    stations_by_line[f'OR|{line_name}'] = line_data['stations']
for line_code, stations in sdata['metro'].items():
    key = f'Metro|Metro {line_code}'
    stations_by_line[key] = stations
for line_name, line_data in sdata['private'].items():
    stations_by_line[f'Private|{line_name}'] = line_data['stations']

# Also build metro code -> name mapping
metro_code_to_key = {}
gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
for _, row in gdf.iterrows():
    metro_code_to_key[row['letter code']] = f'Metro|{row["Name"]}'

# Detect ALL junctions (with fixed angle)
def bearing_at_point(line, point):
    coords = list(line.coords)
    min_dist = float('inf')
    best_seg = None
    for i in range(len(coords) - 1):
        seg = LineString([coords[i], coords[i+1]])
        d = seg.distance(point)
        if d < min_dist:
            min_dist = d
            best_seg = (coords[i], coords[i+1])
    if best_seg is None:
        return None
    p1, p2 = best_seg
    return math.degrees(math.atan2(p2[0] - p1[0], p2[1] - p1[1]))

def track_angle(b1, b2):
    diff = abs(b1 - b2) % 360
    if diff > 90:
        diff = 180 - diff
    return diff

geom_list = list(line_geoms.items())
junctions = []

for i in range(len(geom_list)):
    key1, line1 = geom_list[i]
    for j in range(i+1, len(geom_list)):
        key2, line2 = geom_list[j]
        b1, b2 = line1.bounds, line2.bounds
        if b1[2] < b2[0] or b1[0] > b2[2] or b1[3] < b2[1] or b1[1] > b2[3]:
            continue
        try:
            inter = line1.intersection(line2)
        except:
            continue
        if inter.is_empty:
            continue
        if inter.geom_type == 'Point':
            pts = [inter]
        elif inter.geom_type == 'MultiPoint':
            pts = list(inter.geoms)
        elif inter.geom_type == 'GeometryCollection':
            pts = [g for g in inter.geoms if g.geom_type == 'Point']
        else:
            continue
        for pt in pts:
            br1 = bearing_at_point(line1, pt)
            br2 = bearing_at_point(line2, pt)
            if br1 is None or br2 is None:
                continue
            angle = track_angle(br1, br2)
            junctions.append({
                'key1': key1, 'key2': key2,
                'lat': pt.y, 'lon': pt.x, 'angle': angle,
                'is_junction': angle <= 45.0
            })

# Find junctions between specific line pairs
def find_junctions_between(key_a, key_b):
    results = []
    for j in junctions:
        if (j['key1'] == key_a and j['key2'] == key_b) or \
           (j['key1'] == key_b and j['key2'] == key_a):
            results.append(j)
    return results

# Find nearest station to a point on a given line
def nearest_station(line_key, lat, lon):
    stations = stations_by_line.get(line_key, [])
    best = None
    for s in stations:
        if s.get('lat') is None:
            continue
        d = haversine(s['lat'], s['lon'], lat, lon)
        if best is None or d < best[0]:
            best = (d, s)
    return best

# ============================================================
# VERIFY ROUTE 1: Tobu Airport -> Tokuyama Hirao Airport
# ============================================================
print("=" * 60)
print("ROUTE 1: Okami-Tobu Airport -> Tokuyama Hirao Airport")
print("=" * 60)

route1 = [
    ("OR|OR Okami-Tobu Line", "OR|OR Iwashi Line", "Z -> Iwashi (after Hiryu-bashi)"),
    ("OR|OR Iwashi Line", "OR|OR Main Line", "Iwashi -> OR Main Line"),
    ("OR|OR Main Line", "OR|OR Tokuyama Hirao Airport Line", "OR Main -> TA (airport)"),
]

all_ok_1 = True
for key_a, key_b, desc in route1:
    js = find_junctions_between(key_a, key_b)
    print(f"\n  {desc}")
    print(f"  {key_a.split('|')[1]} <-> {key_b.split('|')[1]}")
    if not js:
        print(f"  *** NO JUNCTION FOUND ***")
        all_ok_1 = False
    else:
        for j in js:
            status = "JUNCTION (<=45)" if j['is_junction'] else "CROSSING (>45)"
            # Find nearest stations
            ns_a = nearest_station(key_a, j['lat'], j['lon'])
            ns_b = nearest_station(key_b, j['lat'], j['lon'])
            print(f"  {status} | {j['angle']:.1f} deg | {j['lat']:.4f}, {j['lon']:.4f}")
            if ns_a:
                print(f"    Nearest on {key_a.split('|')[1]}: {ns_a[1]['name_en']} ({ns_a[0]:.2f} km)")
            if ns_b:
                print(f"    Nearest on {key_b.split('|')[1]}: {ns_b[1]['name_en']} ({ns_b[0]:.2f} km)")
            if not j['is_junction']:
                all_ok_1 = False

print(f"\n  ROUTE 1 VERIFIED: {'YES' if all_ok_1 else 'NO - some junctions missing or are crossings'}")

# ============================================================
# VERIFY ROUTE 2: Tobu Airport -> Fukushima Airport
# ============================================================
print("\n" + "=" * 60)
print("ROUTE 2: Okami-Tobu Airport -> Fukushima Airport")
print("=" * 60)

route2 = [
    ("OR|OR Okami-Tobu Line", "OR|OR Iwashi Line", "Z -> Iwashi (after Hiryu-bashi)"),
    ("OR|OR Iwashi Line", "OR|OR Okami Loop Line", "Iwashi -> Okami Loop"),
    ("OR|OR Okami Loop Line", "OR|OR Fukushima Line", "Loop -> Fukushima Line"),
    ("OR|OR Fukushima Line", "OR|OR Nishi-Harujima Main Line", "Fukushima Line -> Nishi-Harujima"),
    ("OR|OR Nishi-Harujima Main Line", "OR|OR Fukushima Airport Line", "Nishi-Harujima -> Airport Line"),
]

all_ok_2 = True
for key_a, key_b, desc in route2:
    js = find_junctions_between(key_a, key_b)
    print(f"\n  {desc}")
    print(f"  {key_a.split('|')[1]} <-> {key_b.split('|')[1]}")
    if not js:
        print(f"  *** NO JUNCTION FOUND ***")
        all_ok_2 = False
    else:
        for j in js:
            status = "JUNCTION (<=45)" if j['is_junction'] else "CROSSING (>45)"
            ns_a = nearest_station(key_a, j['lat'], j['lon'])
            ns_b = nearest_station(key_b, j['lat'], j['lon'])
            print(f"  {status} | {j['angle']:.1f} deg | {j['lat']:.4f}, {j['lon']:.4f}")
            if ns_a:
                print(f"    Nearest on {key_a.split('|')[1]}: {ns_a[1]['name_en']} ({ns_a[0]:.2f} km)")
            if ns_b:
                print(f"    Nearest on {key_b.split('|')[1]}: {ns_b[1]['name_en']} ({ns_b[0]:.2f} km)")
            if not j['is_junction']:
                all_ok_2 = False

print(f"\n  ROUTE 2 VERIFIED: {'YES' if all_ok_2 else 'NO - some junctions missing or are crossings'}")
