import geopandas as gpd
import sys, math
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

def find_nearby(pt, max_dist=0.3):
    results = []
    for _, row in or_s.iterrows():
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'OR', str(row.get('name_en', '')).strip(), str(row.get('line_name', '')).strip()))
    for _, row in metro.iterrows():
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'Metro', str(row.get('name_en', '')).strip(), str(row.get('line_code', '')).strip()))
    for _, row in priv.iterrows():
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'Private', str(row.get('name_en', '')).strip(), str(row.get('line_name', '')).strip()))
    results.sort()
    return results

# ============================================================
# Check Funabashi — what private lines converge there?
# ============================================================
print("=== FUNABASHI — PRIVATE HUB ===\n")
funabashi_stations = priv[priv['name_en'] == 'Funabashi']
print(f"Private stations named 'Funabashi': {len(funabashi_stations)}")
for _, s in funabashi_stations.iterrows():
    line = str(s.get('line_name', '')).strip()
    print(f"  line={line}")

# All lines at Funabashi (by name, within 0.3 km)
funabashi_pt = funabashi_stations.iloc[0].geometry
nearby = find_nearby(funabashi_pt, max_dist=0.3)
print(f"\nAll stations near Funabashi (0.3 km):")
for d, sys_name, name, line in nearby:
    print(f"  {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")

# ============================================================
# For each private line, list all stations and check for hubs
# ============================================================
print("\n=== ALL PRIVATE LINES — STATION COUNT AND KEY HUBS ===\n")

priv_lines = priv['line_name'].unique()
private_network = defaultdict(list)  # station_name -> [(line, geometry)]

for line_name in sorted([str(l) if l else '' for l in priv_lines]):
    if not line_name or str(line_name) == 'nan':
        continue
    line_stations = priv[priv['line_name'] == line_name].sort_values('sequence')
    print(f"  {line_name} ({len(line_stations)} stations):")
    for _, s in line_stations.iterrows():
        name = str(s.get('name_en', '')).strip()
        private_network[name].append((line_name, s.geometry))
        
        # Check if this station connects to other private lines or OR
        nearby = find_nearby(s.geometry, max_dist=0.3)
        connections = [(d, sy, n, l) for d, sy, n, l in nearby if sy != 'Private' or l != line_name]
        if connections:
            print(f"    {name:<30s} CONNECTS:")
            for d, sy, n, l in connections:
                print(f"      {d:.2f} km  [{sy:>7s}] {n:<30s} line={l}")
    print()

# ============================================================
# TRACE: Can we get from each airport to OR via private lines?
# ============================================================
print("\n=== AIRPORT CONNECTIONS VIA PRIVATE NETWORK ===\n")

# Build adjacency: station -> connected stations (same line or within 0.3 km)
adj = defaultdict(set)
station_info = {}  # name -> (system, line, geometry)

for _, row in priv.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    adj[(name, line)] = set()
    station_info[(name, line)] = ('Private', line, row.geometry)

for _, row in or_s.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    adj[(name, line)] = set()
    station_info[(name, line)] = ('OR', line, row.geometry)

# Connect stations on the same line (consecutive sequence)
for line_name in priv_lines:
    if not line_name or str(line_name) == 'nan':
        continue
    line_stations = priv[priv['line_name'] == line_name].sort_values('sequence')
    prev = None
    for _, s in line_stations.iterrows():
        name = str(s.get('name_en', '')).strip()
        if prev:
            adj[prev].add((name, line_name))
            adj[(name, line_name)].add(prev)
        prev = (name, line_name)

for line_name in or_s['line_name'].unique():
    if not line_name or str(line_name) == 'nan':
        continue
    line_stations = or_s[or_s['line_name'] == line_name].sort_values('sequence')
    prev = None
    for _, s in line_stations.iterrows():
        name = str(s.get('name_en', '')).strip()
        if prev:
            adj[prev].add((name, line_name))
            adj[(name, line_name)].add(prev)
        prev = (name, line_name)

# Connect stations that are physically near each other (different lines)
all_keys = list(station_info.keys())
for i, (k1, v1) in enumerate(station_info.items()):
    for k2, v2 in station_info.items():
        if k1 >= k2:
            continue
        if k1[0] == k2[0] and k1[1] == k2[1]:
            continue  # same station on same line
        d = dist_km(v1[2], v2[2])
        if d < 0.3:
            adj[k1].add(k2)
            adj[k2].add(k1)

# BFS from each airport to find OR Main Line
from collections import deque

def bfs_to_or_main(start_name):
    """BFS from a station name to find OR Main Line connection."""
    start_keys = [k for k in station_info if k[0] == start_name]
    if not start_keys:
        return None, None
    
    visited = set()
    queue = deque()
    for k in start_keys:
        queue.append((k, [k]))
        visited.add(k)
    
    while queue:
        (key, path) = queue.popleft()
        sys_name, line, _ = station_info[key]
        if line == 'OR Main Line':
            return key, path
        for neighbor in adj[key]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))
    
    return None, None

print("--- Okami Tobu Airport → OR Main Line ---")
key, path = bfs_to_or_main('Okami-Tobu Airport')
if path:
    print(f"  FOUND via {len(path)} hops:")
    for k in path:
        sys_name, line, _ = station_info[k]
        print(f"    {k[0]:<30s} [{sys_name:>7s}] {line}")
else:
    print("  NO CONNECTION FOUND")

print("\n--- Tokuyama Hirao Airport → OR Main Line ---")
key, path = bfs_to_or_main('Tokuyama Hirao Airport')
if path:
    print(f"  FOUND via {len(path)} hops:")
    for k in path:
        sys_name, line, _ = station_info[k]
        print(f"    {k[0]:<30s} [{sys_name:>7s}] {line}")
else:
    print("  NO CONNECTION FOUND")

print("\n--- Fukushima Airport → OR Main Line ---")
key, path = bfs_to_or_main('Fukushima Airport')
if path:
    print(f"  FOUND via {len(path)} hops:")
    for k in path:
        sys_name, line, _ = station_info[k]
        print(f"    {k[0]:<30s} [{sys_name:>7s}] {line}")
else:
    print("  NO CONNECTION FOUND")

# ============================================================
# Check key private hubs: Funabashi, Yao, and other transfer points
# ============================================================
print("\n=== KEY PRIVATE HUB STATIONS ===\n")

# Find stations that appear on multiple private lines
multi_line_stations = defaultdict(set)
for name, lines in private_network.items():
    for line, _ in lines:
        multi_line_stations[name].add(line)

hubs = {name: lines for name, lines in multi_line_stations.items() if len(lines) > 1}
print(f"Private stations on multiple lines ({len(hubs)}):")
for name, lines in sorted(hubs.items(), key=lambda x: -len(x[1])):
    print(f"  {name:<30s} lines: {', '.join(sorted(lines))}")
