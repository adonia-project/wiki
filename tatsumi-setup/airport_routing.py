import json, sys, math
from collections import defaultdict, deque
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Build station list with system/line info
all_stations = []

# Metro
for line_code, stations in data['metro'].items():
    for s in stations:
        s['system'] = 'Metro'
        s['line_code'] = line_code
        s['line_name'] = f"Metro {line_code}"
        all_stations.append(s)

# OR
for line_name, line_data in data['or'].items():
    code = line_data.get('code', '')
    for s in line_data['stations']:
        s['system'] = 'OR'
        s['line_code'] = code
        s['line_name'] = line_name
        all_stations.append(s)

# Private
for line_name, line_data in data['private'].items():
    code = line_data.get('code', '')
    for s in line_data['stations']:
        s['system'] = 'Private'
        s['line_code'] = code
        s['line_name'] = line_name
        all_stations.append(s)

# Build graph
# Nodes: (system, line_code, sequence) — unique per station on each line
# Edges:
#   1. Consecutive stations on same line (distance-weighted)
#   2. Transfer edges between stations at same location (different lines, within 0.003°)

def haversine(lat1, lon1, lat2, lon2):
    """Distance in km"""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

# Build adjacency list
graph = defaultdict(list)  # node -> [(neighbor, distance_km, edge_type)]
node_info = {}  # node -> station info

for s in all_stations:
    node = (s['system'], s['line_code'], s['line_name'], s['sequence'])
    node_info[node] = s

# Edge type 1: consecutive stations on same line
# Group by line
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

# Edge type 2: transfers between lines at same location
# Group stations by approximate location
loc_groups = defaultdict(list)
for s in all_stations:
    # Round to ~0.002° (~200m) for grouping
    key = (round(s['lat'], 3), round(s['lon'], 3))
    loc_groups[key].append(s)

transfer_count = 0
for loc_key, stations in loc_groups.items():
    if len(stations) < 2:
        continue
    # Check all pairs
    for i in range(len(stations)):
        for j in range(i+1, len(stations)):
            s1 = stations[i]
            s2 = stations[j]
            # Must be on different lines
            if s1['line_name'] == s2['line_name']:
                continue
            dist = haversine(s1['lat'], s1['lon'], s2['lat'], s2['lon'])
            if dist < 0.5:  # Within 500m = transfer
                node1 = (s1['system'], s1['line_code'], s1['line_name'], s1['sequence'])
                node2 = (s2['system'], s2['line_code'], s2['line_name'], s2['sequence'])
                # Transfer penalty: 5 minutes = ~3km equivalent
                transfer_penalty = 3.0
                graph[node1].append((node2, transfer_penalty, 'transfer'))
                graph[node2].append((node1, transfer_penalty, 'transfer'))
                transfer_count += 1

print(f"Graph: {len(node_info)} nodes, {sum(len(v) for v in graph.values())} edges, {transfer_count} transfer edges")

# Dijkstra's algorithm with path tracking
import heapq

def find_route(start_nodes, end_nodes, label=""):
    """Find shortest path from any start node to any end node"""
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
        return None

    # Reconstruct path
    path = []
    current = found
    while current in prev:
        edge_type = prev[current][1]
        path.append((current, edge_type))
        current = prev[current][0]
    path.append((start, 'start'))
    path.reverse()

    total_dist = 0
    line_segments = []
    current_line = None
    segment_start = None
    segment_dist = 0
    transfers = []

    for i, (node, edge_type) in enumerate(path):
        info = node_info.get(node, {})
        name = info.get('name_en', '?').split(' (')[0]
        sys_line = f"{node[0]} {node[1]} {node[2]}"

        if edge_type == 'transfer':
            transfers.append(name)

        if i == 0:
            current_line = (node[0], node[1], node[2])
            segment_start = name
            segment_dist = 0
        elif edge_type == 'transfer':
            # End previous segment
            prev_info = node_info.get(path[i-1][0], {})
            prev_name = prev_info.get('name_en', '?').split(' (')[0]
            line_segments.append({
                'line': current_line,
                'from': segment_start,
                'to': prev_name,
                'dist': segment_dist
            })
            # Start new segment
            current_line = (node[0], node[1], node[2])
            segment_start = name
            segment_dist = 0

        if i > 0:
            prev_node = path[i-1][0]
            for v, w, et in graph[prev_node]:
                if v == node and et == 'line':
                    segment_dist += w
                    total_dist += w
                    break

    # Final segment
    if path:
        last_info = node_info.get(path[-1][0], {})
        last_name = last_info.get('name_en', '?').split(' (')[0]
        if segment_start != last_name:
            line_segments.append({
                'line': current_line,
                'from': segment_start,
                'to': last_name,
                'dist': segment_dist
            })

    print(f"\n  {label}:")
    print(f"  Total distance: {total_dist:.1f} km")
    print(f"  Transfers: {len(transfers)}")
    print(f"  Segments: {len(line_segments)}")
    for seg in line_segments:
        line_label = f"{seg['line'][0]} {seg['line'][1]}"
        if seg['line'][2] and seg['line'][2] != f"Metro {seg['line'][1]}":
            line_label += f" ({seg['line'][2]})"
        print(f"    {line_label}: {seg['from']} → {seg['to']} ({seg['dist']:.1f} km)")
    if transfers:
        print(f"  Transfer stations: {transfers}")

    # Print full station list
    print(f"  Full route ({len(path)} stops):")
    for i, (node, edge_type) in enumerate(path):
        info = node_info.get(node, {})
        name = info.get('name_en', '?').split(' (')[0]
        jp = info.get('name_jp', '')
        line_label = f"{node[0]} {node[1]}"
        marker = "  ↔ TRANSFER" if edge_type == 'transfer' else ""
        print(f"    {i+1:2d}. [{line_label:6s}] {name} ({jp}){marker}")

    return total_dist

# Find airports
def find_airport_nodes(airport_name):
    nodes = []
    for node, info in node_info.items():
        if airport_name.lower() in info.get('name_en', '').lower():
            nodes.append(node)
    return nodes

tobu = find_airport_nodes("Okami-Tobu Airport")
fukushima = find_airport_nodes("Fukushima Airport")
hirao = find_airport_nodes("Tokuyama Hirao Airport")

print(f"\nAirport nodes:")
print(f"  Okami-Tobu: {len(tobu)} nodes")
print(f"  Fukushima: {len(fukushima)} nodes")
print(f"  Hirao: {len(hirao)} nodes")

# Route 1: Okami-Tobu → Fukushima Airport
find_route(tobu, fukushima, "Okami-Tobu Airport → Fukushima Airport")

# Route 2: Okami-Tobu → Hirao Airport
find_route(tobu, hirao, "Okami-Tobu Airport → Tokuyama Hirao Airport")
