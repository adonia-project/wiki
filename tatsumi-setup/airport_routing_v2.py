import json, sys, math
from collections import defaultdict
import heapq
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

all_stations = []
for line_code, stations in data['metro'].items():
    for s in stations:
        s['system'] = 'Metro'
        s['line_code'] = line_code
        s['line_name'] = f"Metro {line_code}"
        all_stations.append(s)
for line_name, line_data in data['or'].items():
    for s in line_data['stations']:
        s['system'] = 'OR'
        s['line_code'] = line_data.get('code', '')
        s['line_name'] = line_name
        all_stations.append(s)
for line_name, line_data in data['private'].items():
    for s in line_data['stations']:
        s['system'] = 'Private'
        s['line_code'] = line_data.get('code', '')
        s['line_name'] = line_name
        all_stations.append(s)

# Build graph with 3km transfer threshold
graph = defaultdict(list)
node_info = {}

for s in all_stations:
    node = (s['system'], s['line_code'], s['line_name'], s['sequence'])
    node_info[node] = s

# Same-line edges
lines = defaultdict(list)
for s in all_stations:
    key = (s['system'], s['line_code'], s['line_name'])
    lines[key].append(s)

for (sys_name, line_code, line_name), stations in lines.items():
    stations.sort(key=lambda x: x['sequence'])
    for i in range(len(stations) - 1):
        s1 = stations[i]
        s2 = stations[i+1]
        node1 = (sys_name, line_code, line_name, s1['sequence'])
        node2 = (sys_name, line_code, line_name, s2['sequence'])
        dist = haversine(s1['lat'], s1['lon'], s2['lat'], s2['lon'])
        graph[node1].append((node2, dist, 'line'))
        graph[node2].append((node1, dist, 'line'))

# Transfer edges — 3km threshold for airport connector lines
transfer_count = 0
for i, s1 in enumerate(all_stations):
    for j, s2 in enumerate(all_stations):
        if i >= j:
            continue
        if s1['line_name'] == s2['line_name']:
            continue
        if s1.get('lat') is None or s2.get('lat') is None:
            continue
        dist = haversine(s1['lat'], s1['lon'], s2['lat'], s2['lon'])
        if dist < 3.0:  # 3km threshold
            node1 = (s1['system'], s1['line_code'], s1['line_name'], s1['sequence'])
            node2 = (s2['system'], s2['line_code'], s2['line_name'], s2['sequence'])
            # Transfer penalty: 5 min ≈ 3km, but scale with actual distance
            transfer_penalty = 3.0 + dist * 0.5  # Base + distance factor
            graph[node1].append((node2, transfer_penalty, 'transfer'))
            graph[node2].append((node1, transfer_penalty, 'transfer'))
            transfer_count += 1

print(f"Graph: {len(node_info)} nodes, {sum(len(v) for v in graph.values())} edges, {transfer_count} transfer edges (3km threshold)")

def find_route(start_nodes, end_nodes, label=""):
    dist = {}
    prev = {}
    pq = []
    for start in start_nodes:
        dist[start] = 0
        heapq.heappush(pq, (0, start))

    found = None
    while pq:
        d, u = heapq.heappop(pq)
        if u in end_nodes:
            found = u
            break
        if d > dist.get(u, float('inf')):
            continue
        for v, w, edge_type in graph[u]:
            new_dist = d + w
            if new_dist < dist.get(v, float('inf')):
                dist[v] = new_dist
                prev[v] = (u, edge_type)
                heapq.heappush(pq, (new_dist, v))

    if not found:
        print(f"\n  {label}: NO ROUTE FOUND")
        return

    # Reconstruct path
    path = []
    current = found
    while current in prev:
        edge_type = prev[current][1]
        path.append((current, edge_type))
        current = prev[current][0]
    path.append((current, 'start'))
    path.reverse()

    # Calculate segments
    total_line_dist = 0
    total_transfer_penalty = 0
    segments = []
    current_line = None
    segment_start = None
    segment_stations = []
    transfers = []

    for i, (node, edge_type) in enumerate(path):
        info = node_info.get(node, {})
        name = info.get('name_en', '?').split(' (')[0]
        line_key = (node[0], node[1], node[2])

        if i == 0:
            current_line = line_key
            segment_start = name
            segment_stations = [name]
        elif edge_type == 'transfer':
            # End previous segment
            for v, w, et in graph[path[i-1][0]]:
                if v == node and et == 'transfer':
                    total_transfer_penalty += w
                    break
            segments.append({
                'line': current_line,
                'from': segment_start,
                'to': name,
                'stations': segment_stations + [name],
                'stops': len(segment_stations)
            })
            transfers.append({
                'at': name,
                'from_line': current_line,
                'to_line': line_key,
                'dist': haversine(info['lat'], info['lon'],
                    node_info[path[i-1][0]]['lat'], node_info[path[i-1][0]]['lon'])
            })
            current_line = line_key
            segment_start = name
            segment_stations = [name]
        elif edge_type == 'line':
            prev_node = path[i-1][0]
            for v, w, et in graph[prev_node]:
                if v == node and et == 'line':
                    total_line_dist += w
                    break
            segment_stations.append(name)

    # Final segment
    if segment_stations:
        last_name = node_info.get(path[-1][0], {}).get('name_en', '?').split(' (')[0]
        segments.append({
            'line': current_line,
            'from': segment_start,
            'to': last_name,
            'stations': segment_stations,
            'stops': len(segment_stations)
        })

    print(f"\n  {label}:")
    print(f"  Total line distance: {total_line_dist:.1f} km")
    print(f"  Transfer penalty: {total_transfer_penalty:.1f} km equiv")
    print(f"  Total cost: {total_line_dist + total_transfer_penalty:.1f}")
    print(f"  Transfers: {len(transfers)}")
    print(f"  Segments: {len(segments)}")

    print(f"\n  ROUTE:")
    for seg in segments:
        line_label = f"{seg['line'][0]} {seg['line'][1]}"
        if seg['line'][2] and seg['line'][2] != f"Metro {seg['line'][1]}":
            line_label = seg['line'][2]
        print(f"    [{line_label}] {seg['from']} → {seg['to']} ({seg['stops']} stops)")

    if transfers:
        print(f"\n  TRANSFERS:")
        for t in transfers:
            from_label = t['from_line'][2] if t['from_line'][2] else f"{t['from_line'][0]} {t['from_line'][1]}"
            to_label = t['to_line'][2] if t['to_line'][2] else f"{t['to_line'][0]} {t['to_line'][1]}"
            print(f"    @ {t['at']} — {from_label} → {to_label} ({t['dist']:.2f} km walk)")

    # Full station list
    print(f"\n  FULL STATION LIST ({len(path)} stops):")
    for i, (node, edge_type) in enumerate(path):
        info = node_info.get(node, {})
        name = info.get('name_en', '?').split(' (')[0]
        jp = info.get('name_jp', '')
        line_label = f"{node[0]} {node[1]}"
        marker = " ← TRANSFER" if edge_type == 'transfer' else ""
        print(f"    {i+1:3d}. [{line_label:6s}] {name} ({jp}){marker}")

# Find airports
def find_nodes(name_pattern):
    return [n for n, info in node_info.items() if name_pattern.lower() in info.get('name_en', '').lower()]

tobu = find_nodes("Okami-Tobu Airport")
fukushima = find_nodes("Fukushima Airport")
hirao = find_nodes("Tokuyama Hirao Airport")

print(f"\nAirport nodes: Tobu={len(tobu)}, Fukushima={len(fukushima)}, Hirao={len(hirao)}")

find_route(tobu, fukushima, "Okami-Tobu Airport → Fukushima Airport")
find_route(tobu, hirao, "Okami-Tobu Airport → Tokuyama Hirao Airport")
