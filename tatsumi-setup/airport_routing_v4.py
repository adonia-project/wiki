import geopandas as gpd, json, sys, math, heapq
from shapely.geometry import LineString, Point
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# ============================================================
# 1. Load line geometries
# ============================================================
line_geoms = {}  # line_name -> (system, shapely LineString)

# Metro
gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
for _, row in gdf.iterrows():
    name = f'Metro {row["letter code"]}'
    line_geoms[name] = ('Metro', row.geometry)

# Private
gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')
for _, row in gdf.iterrows():
    name = f'Private {row["line_name"]}'
    line_geoms[name] = ('Private', row.geometry)

# OR
gdf = gpd.read_file(f'{base}\\OR Railways\\Okami City Netwrok.gpkg', layer='Okami City Netwrok')
for _, row in gdf.iterrows():
    name = f'OR {row["Line Name"]}'
    line_geoms[name] = ('OR', row.geometry)

# ============================================================
# 2. Load station data
# ============================================================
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

# ============================================================
# 3. Detect junction nodes (≤45° angle)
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

junctions = []
line_list = list(line_geoms.items())

for i in range(len(line_list)):
    name1, (sys1, line1) = line_list[i]
    for j in range(i+1, len(line_list)):
        name2, (sys2, line2) = line_list[j]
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
                    'line1': name1, 'line2': name2,
                    'lat': pt.y, 'lon': pt.x, 'angle': angle
                })

print(f"Loaded {len(line_geoms)} lines, {len(all_stations)} stations, {len(junctions)} junction nodes")

# ============================================================
# 4. Build graph with junction-based transfers
# ============================================================
graph = defaultdict(list)
node_info = {}

for s in all_stations:
    node = (s['system'], s['line_code'], s['line_name'], s['sequence'])
    node_info[node] = s

# Same-line edges (consecutive stations)
lines_grouped = defaultdict(list)
for s in all_stations:
    key = (s['system'], s['line_code'], s['line_name'])
    lines_grouped[key].append(s)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

for (sys_name, line_code, line_name), stations in lines_grouped.items():
    stations.sort(key=lambda x: x['sequence'])
    for i in range(len(stations) - 1):
        s1, s2 = stations[i], stations[i+1]
        n1 = (sys_name, line_code, line_name, s1['sequence'])
        n2 = (sys_name, line_code, line_name, s2['sequence'])
        d = haversine(s1['lat'], s1['lon'], s2['lat'], s2['lon'])
        graph[n1].append((n2, d, 'line'))
        graph[n2].append((n1, d, 'line'))

# Transfer edges at shared coordinates (stations at same location, <0.5km)
for i, s1 in enumerate(all_stations):
    for j, s2 in enumerate(all_stations):
        if i >= j or s1['line_name'] == s2['line_name']:
            continue
        if s1.get('lat') is None or s2.get('lat') is None:
            continue
        d = haversine(s1['lat'], s1['lon'], s2['lat'], s2['lon'])
        if d < 0.5:
            n1 = (s1['system'], s1['line_code'], s1['line_name'], s1['sequence'])
            n2 = (s2['system'], s2['line_code'], s2['line_name'], s2['sequence'])
            graph[n1].append((n2, 0.5, 'transfer'))
            graph[n2].append((n1, 0.5, 'transfer'))

# Junction-based transfers: for each junction, find nearest stations on each line
for j in junctions:
    # Find nearest station on line1
    best1 = None
    best2 = None
    for s in all_stations:
        if s.get('lat') is None:
            continue
        d = haversine(s['lat'], s['lon'], j['lat'], j['lon'])
        if s['line_name'] == j['line1'] or f"{s['system']} {s['line_code']}" == j['line1']:
            if best1 is None or d < best1[0]:
                best1 = (d, s)
        if s['line_name'] == j['line2'] or f"{s['system']} {s['line_code']}" == j['line2']:
            if best2 is None or d < best2[0]:
                best2 = (d, s)

    if best1 and best2 and best1[0] < 5.0 and best2[0] < 5.0:
        s1 = best1[1]
        s2 = best2[1]
        n1 = (s1['system'], s1['line_code'], s1['line_name'], s1['sequence'])
        n2 = (s2['system'], s2['line_code'], s2['line_name'], s2['sequence'])
        # Only add if not already connected
        already = any(v == n2 for v, w, et in graph[n1])
        if not already:
            # Penalty based on distance from station to junction
            penalty = max(best1[0], best2[0]) * 0.5 + 0.5
            graph[n1].append((n2, penalty, 'junction'))
            graph[n2].append((n1, penalty, 'junction'))

# ============================================================
# 5. Dijkstra routing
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
        lk = (node[0], node[1], node[2])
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
        ln = seg['line'][2] if seg['line'][2] and seg['line'][2] != f"Metro {seg['line'][1]}" else f"{seg['line'][0]} {seg['line'][1]}"
        print(f"    [{ln}] {seg['from']} -> {seg['to']} ({seg['stops']} stops)")
    if transfers:
        print(f"\n  TRANSFERS:")
        for t in transfers:
            fl = t['from'][2] if t['from'][2] and t['from'][2] != f"Metro {t['from'][1]}" else f"{t['from'][0]} {t['from'][1]}"
            tl = t['to'][2] if t['to'][2] and t['to'][2] != f"Metro {t['to'][1]}" else f"{t['to'][0]} {t['to'][1]}"
            jtype = "JUNCTION" if t['type'] == 'junction' else "STATION"
            print(f"    [{jtype}] @ {t['at']} -- {fl} -> {tl} ({t['walk']:.2f} km)")
    print(f"\n  FULL ROUTE ({len(path)} stops):")
    for i, (node, et) in enumerate(path):
        info = node_info.get(node, {})
        name = info.get('name_en', '?').split(' (')[0]
        jp = info.get('name_jp', '')
        lc = f"{node[0]} {node[1]}"
        m = ""
        if et == 'transfer': m = " <-- STATION TRANSFER"
        elif et == 'junction': m = " <-- JUNCTION TRANSFER"
        print(f"    {i+1:3d}. [{lc:6s}] {name} ({jp}){m}")

# ============================================================
# 6. Run airport routes
# ============================================================
tobu = find_nodes("Okami-Tobu Airport")
fukushima = find_nodes("Fukushima Airport")
hirao = find_nodes("Tokuyama Hirao Airport")

print(f"\nAirport nodes: Tobu={len(tobu)}, Fukushima={len(fukushima)}, Hirao={len(hirao)}")

find_route(tobu, fukushima, "Okami-Tobu Airport -> Fukushima Airport")
find_route(tobu, hirao, "Okami-Tobu Airport -> Tokuyama Hirao Airport")
