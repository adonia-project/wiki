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
        s['system'] = 'Metro'; s['line_code'] = line_code; s['line_name'] = f"Metro {line_code}"
        all_stations.append(s)
for line_name, line_data in data['or'].items():
    for s in line_data['stations']:
        s['system'] = 'OR'; s['line_code'] = line_data.get('code', ''); s['line_name'] = line_name
        all_stations.append(s)
for line_name, line_data in data['private'].items():
    for s in line_data['stations']:
        s['system'] = 'Private'; s['line_code'] = line_data.get('code', ''); s['line_name'] = line_name
        all_stations.append(s)

# Build graph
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
        s1, s2 = stations[i], stations[i+1]
        n1 = (sys_name, line_code, line_name, s1['sequence'])
        n2 = (sys_name, line_code, line_name, s2['sequence'])
        d = haversine(s1['lat'], s1['lon'], s2['lat'], s2['lon'])
        graph[n1].append((n2, d, 'line'))
        graph[n2].append((n1, d, 'line'))

# Transfer edges at shared coordinates (0.5km)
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
            graph[n1].append((n2, 1.0, 'transfer'))
            graph[n2].append((n1, 1.0, 'transfer'))

# FORCE connections where line endpoints touch other lines
# For each terminal station (first/last on a line), find nearest station on another line
terminal_forced = []
for (sys_name, line_code, line_name), stations in lines.items():
    if len(stations) < 1:
        continue
    for terminal in [stations[0], stations[-1]]:
        tn = (sys_name, line_code, line_name, terminal['sequence'])
        best = None
        for other in all_stations:
            if other['line_name'] == line_name:
                continue
            if other.get('lat') is None:
                continue
            d = haversine(terminal['lat'], terminal['lon'], other['lat'], other['lon'])
            if d < 3.0 and (best is None or d < best[0]):
                best = (d, other)
        if best and best[0] > 0.5:  # Only add if not already connected
            on = (best[1]['system'], best[1]['line_code'], best[1]['line_name'], best[1]['sequence'])
            penalty = 1.0 + best[0] * 0.3  # Walk distance as penalty
            graph[tn].append((on, penalty, 'transfer'))
            graph[on].append((tn, penalty, 'transfer'))
            terminal_forced.append((terminal['name_en'], best[1]['name_en'], best[0], line_name, best[1]['line_name']))

print(f"Forced {len(terminal_forced)} terminal connections:")
for t_name, o_name, dist, t_line, o_line in terminal_forced:
    print(f"  {t_line} → {o_line}: {t_name} ↔ {o_name} ({dist:.2f} km)")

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

    total_dist = 0
    segments = []; current_line = None; seg_start = None; seg_stations = []
    transfers = []
    for i, (node, et) in enumerate(path):
        info = node_info.get(node, {})
        name = info.get('name_en', '?').split(' (')[0]
        lk = (node[0], node[1], node[2])
        if i == 0:
            current_line = lk; seg_start = name; seg_stations = [name]
        elif et == 'transfer':
            prev_info = node_info.get(path[i-1][0], {})
            prev_name = prev_info.get('name_en', '?').split(' (')[0]
            walk_d = haversine(info['lat'], info['lon'], prev_info['lat'], prev_info['lon'])
            segments.append({'line': current_line, 'from': seg_start, 'to': prev_name, 'stops': len(seg_stations), 'dist': 0})
            transfers.append({'at': name, 'from': current_line, 'to': lk, 'walk': walk_d})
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
        print(f"    [{ln}] {seg['from']} → {seg['to']} ({seg['stops']} stops)")
    if transfers:
        print(f"\n  TRANSFERS:")
        for t in transfers:
            fl = t['from'][2] if t['from'][2] and t['from'][2] != f"Metro {t['from'][1]}" else f"{t['from'][0]} {t['from'][1]}"
            tl = t['to'][2] if t['to'][2] and t['to'][2] != f"Metro {t['to'][1]}" else f"{t['to'][0]} {t['to'][1]}"
            print(f"    @ {t['at']} — {fl} → {tl} ({t['walk']:.2f} km walk)")
    print(f"\n  FULL ROUTE ({len(path)} stops):")
    for i, (node, et) in enumerate(path):
        info = node_info.get(node, {})
        name = info.get('name_en', '?').split(' (')[0]
        jp = info.get('name_jp', '')
        lc = f"{node[0]} {node[1]}"
        m = " ← TRANSFER" if et == 'transfer' else ""
        print(f"    {i+1:3d}. [{lc:6s}] {name} ({jp}){m}")

def find_nodes(pat):
    return [n for n, info in node_info.items() if pat.lower() in info.get('name_en', '').lower()]

tobu = find_nodes("Okami-Tobu Airport")
fukushima = find_nodes("Fukushima Airport")
hirao = find_nodes("Tokuyama Hirao Airport")

find_route(tobu, fukushima, "Okami-Tobu Airport → Fukushima Airport")
find_route(tobu, hirao, "Okami-Tobu Airport → Tokuyama Hirao Airport")
