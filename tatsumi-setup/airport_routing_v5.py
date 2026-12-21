import geopandas as gpd, json, sys, math, heapq
from shapely.geometry import LineString, Point
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# ============================================================
# 1. Load line geometries
# ============================================================
line_geoms = {}  # "System|line_name" -> shapely LineString

gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
for _, row in gdf.iterrows():
    key = f'Metro|{row["Name"]}'
    line_geoms[key] = row.geometry

gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')
for _, row in gdf.iterrows():
    key = f'Private|{row["line_name"]}'
    line_geoms[key] = row.geometry

gdf = gpd.read_file(f'{base}\\OR Railways\\Okami City Netwrok.gpkg', layer='Okami City Netwrok')
for _, row in gdf.iterrows():
    key = f'OR|{row["Line Name"]}'
    line_geoms[key] = row.geometry

# ============================================================
# 2. Load station data
# ============================================================
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    sdata = json.load(f)

all_stations = []
for line_code, stations in sdata['metro'].items():
    for s in stations:
        s['system'] = 'Metro'
        s['line_code'] = line_code
        s['line_key'] = f'Metro|Metro {line_code}'  # line_name in geometry is "Metro M" etc
        # But the geometry Name is "Miyoshi Line" etc, not "Metro M"
        # We need to match by line_code
        all_stations.append(s)
for line_name, line_data in sdata['or'].items():
    for s in line_data['stations']:
        s['system'] = 'OR'
        s['line_code'] = line_data.get('code', '')
        s['line_key'] = f'OR|{line_name}'
        all_stations.append(s)
for line_name, line_data in sdata['private'].items():
    for s in line_data['stations']:
        s['system'] = 'Private'
        s['line_code'] = line_data.get('code', '')
        s['line_key'] = f'Private|{line_name}'
        all_stations.append(s)

# Build a mapping from metro line code to geometry key
# Geometry keys for metro are like "Metro|Miyoshi Line"
# Station line_code is like "M"
# We need to map: "Metro|M" -> "Metro|Miyoshi Line"
metro_code_to_name = {}
for _, row in gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO').iterrows():
    metro_code_to_name[row['letter code']] = f'Metro|{row["Name"]}'

# Fix metro station line_key
for s in all_stations:
    if s['system'] == 'Metro':
        s['line_key'] = metro_code_to_name.get(s['line_code'], f'Metro|Metro {s["line_code"]}')

# ============================================================
# 3. Detect junctions
# ============================================================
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

def angle_between(b1, b2):
    diff = abs(b1 - b2) % 360
    return min(diff, 360 - diff)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

junctions = []
geom_list = list(line_geoms.items())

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
            angle = angle_between(br1, br2)
            if angle <= 45.0:
                junctions.append({
                    'key1': key1, 'key2': key2,
                    'lat': pt.y, 'lon': pt.x, 'angle': angle
                })

print(f"Loaded {len(line_geoms)} lines, {len(all_stations)} stations, {len(junctions)} junctions")

# ============================================================
# 4. Build graph
# ============================================================
graph = defaultdict(list)
node_info = {}

for s in all_stations:
    node = (s['system'], s['line_code'], s['line_key'], s['sequence'])
    node_info[node] = s

# Same-line edges
lines_grouped = defaultdict(list)
for s in all_stations:
    lines_grouped[s['line_key']].append(s)

for line_key, stations in lines_grouped.items():
    stations.sort(key=lambda x: x['sequence'])
    for i in range(len(stations) - 1):
        s1, s2 = stations[i], stations[i+1]
        n1 = (s1['system'], s1['line_code'], s1['line_key'], s1['sequence'])
        n2 = (s2['system'], s2['line_code'], s2['line_key'], s2['sequence'])
        d = haversine(s1['lat'], s1['lon'], s2['lat'], s2['lon'])
        graph[n1].append((n2, d, 'line'))
        graph[n2].append((n1, d, 'line'))

# Station transfers (same location, different lines)
for i, s1 in enumerate(all_stations):
    for j, s2 in enumerate(all_stations):
        if i >= j or s1['line_key'] == s2['line_key']:
            continue
        if s1.get('lat') is None or s2.get('lat') is None:
            continue
        d = haversine(s1['lat'], s1['lon'], s2['lat'], s2['lon'])
        if d < 0.5:
            n1 = (s1['system'], s1['line_code'], s1['line_key'], s1['sequence'])
            n2 = (s2['system'], s2['line_code'], s2['line_key'], s2['sequence'])
            graph[n1].append((n2, 0.5, 'transfer'))
            graph[n2].append((n1, 0.5, 'transfer'))

# Junction-based transfers
junction_transfers_added = 0
for j in junctions:
    # Find nearest station on each line
    best1 = None; best2 = None
    for s in all_stations:
        if s.get('lat') is None:
            continue
        d = haversine(s['lat'], s['lon'], j['lat'], j['lon'])
        if s['line_key'] == j['key1']:
            if best1 is None or d < best1[0]:
                best1 = (d, s)
        if s['line_key'] == j['key2']:
            if best2 is None or d < best2[0]:
                best2 = (d, s)

    if best1 and best2 and best1[0] < 5.0 and best2[0] < 5.0:
        s1 = best1[1]; s2 = best2[1]
        n1 = (s1['system'], s1['line_code'], s1['line_key'], s1['sequence'])
        n2 = (s2['system'], s2['line_code'], s2['line_key'], s2['sequence'])
        already = any(v == n2 for v, w, et in graph[n1])
        if not already:
            penalty = max(best1[0], best2[0]) * 0.3 + 0.5
            graph[n1].append((n2, penalty, 'junction'))
            graph[n2].append((n1, penalty, 'junction'))
            junction_transfers_added += 1

print(f"Added {junction_transfers_added} junction transfers")

# ============================================================
# 5. Dijkstra
# ============================================================
def find_nodes(pattern):
    return [n for n, info in node_info.items() if pattern.lower() in info.get('name_en', '').lower()]

def find_route(starts, ends, label):
    dist = {}; prev = {}; pq = []
    for s in starts:
        dist[s] = 0; heapq.heappush(pq, (0, s))
    found = None
    while pq:
        d, u = heapq.heappop(pq)
        if u in ends: found = u; break
        if d > dist.get(u, float('inf')): continue
        for v, w, et in graph[u]:
            nd = d + w
            if nd < dist.get(v, float('inf')):
                dist[v] = nd; prev[v] = (u, et); heapq.heappush(pq, (nd, v))
    if not found:
        print(f"\n  {label}: NO ROUTE"); return

    path = []; current = found
    while current in prev:
        path.append((current, prev[current][1])); current = prev[current][0]
    path.append((current, 'start')); path.reverse()

    total_dist = 0; transfers = []; segments = []
    current_line = None; seg_start = None; seg_stations = []

    for i, (node, et) in enumerate(path):
        info = node_info.get(node, {})
        name = info.get('name_en', '?').split(' (')[0]
        lk = node[2]  # line_key
        if i == 0:
            current_line = lk; seg_start = name; seg_stations = [name]
        elif et in ('transfer', 'junction'):
            prev_info = node_info.get(path[i-1][0], {})
            prev_name = prev_info.get('name_en', '?').split(' (')[0]
            segments.append({'line': current_line, 'from': seg_start, 'to': prev_name, 'stops': len(seg_stations)})
            walk_d = haversine(info.get('lat', 0), info.get('lon', 0), prev_info.get('lat', 0), prev_info.get('lon', 0))
            transfers.append({'at': name, 'from': current_line, 'to': lk, 'walk': walk_d, 'type': et})
            current_line = lk; seg_start = name; seg_stations = [name]
        else:
            for v, w, e2 in graph[path[i-1][0]]:
                if v == node and e2 == 'line': total_dist += w; break
            seg_stations.append(name)
    if seg_stations:
        last = node_info.get(path[-1][0], {}).get('name_en', '?').split(' (')[0]
        segments.append({'line': current_line, 'from': seg_start, 'to': last, 'stops': len(seg_stations)})

    print(f"\n  {label}:")
    print(f"  Total rail distance: {total_dist:.1f} km")
    print(f"  Transfers: {len(transfers)}")
    print(f"\n  ROUTE:")
    for seg in segments:
        # Extract line name from key
        ln = seg['line'].split('|')[1] if '|' in seg['line'] else seg['line']
        print(f"    [{ln}] {seg['from']} -> {seg['to']} ({seg['stops']} stops)")
    if transfers:
        print(f"\n  TRANSFERS:")
        for t in transfers:
            fl = t['from'].split('|')[1] if '|' in t['from'] else t['from']
            tl = t['to'].split('|')[1] if '|' in t['to'] else t['to']
            jtype = "JUNCTION" if t['type'] == 'junction' else "STATION"
            print(f"    [{jtype}] @ {t['at']} -- {fl} -> {tl} ({t['walk']:.2f} km)")
    print(f"\n  FULL ROUTE ({len(path)} stops):")
    for i, (node, et) in enumerate(path):
        info = node_info.get(node, {})
        name = info.get('name_en', '?').split(' (')[0]
        jp = info.get('name_jp', '')
        ln = node[2].split('|')[1] if '|' in node[2] else node[2]
        m = ""
        if et == 'transfer': m = " <-- STATION"
        elif et == 'junction': m = " <-- JUNCTION"
        print(f"    {i+1:3d}. [{ln[:20]:20s}] {name} ({jp}){m}")

# ============================================================
# 6. Run
# ============================================================
tobu = find_nodes("Okami-Tobu Airport")
fukushima = find_nodes("Fukushima Airport")
hirao = find_nodes("Tokuyama Hirao Airport")

print(f"\nAirport nodes: Tobu={len(tobu)}, Fukushima={len(fukushima)}, Hirao={len(hirao)}")

find_route(tobu, fukushima, "Okami-Tobu Airport -> Fukushima Airport")
find_route(tobu, hirao, "Okami-Tobu Airport -> Tokuyama Hirao Airport")
