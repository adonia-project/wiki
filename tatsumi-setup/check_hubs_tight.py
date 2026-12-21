import geopandas as gpd
import sys, re, math
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

def dk(p1, p2):
    dx=(p1.x-p2.x)*106.5; dy=(p1.y-p2.y)*111.0
    return math.sqrt(dx*dx+dy*dy)

def base_name(n):
    return re.sub(r'\s*\([A-Z]{1,2}\)$', '', n).strip()

# Build list of all stations
stations = []
for idx, row in metro.iterrows():
    stations.append({
        'idx': idx,
        'name': str(row.get('name_en', '')).strip(),
        'base': base_name(str(row.get('name_en', ''))),
        'line': str(row.get('line_code', '')).strip(),
        'seq': int(row['sequence']) if row['sequence'] else 0,
        'geom': row.geometry,
        'lat': row.geometry.y,
        'lon': row.geometry.x,
    })

# For each pair of stations on DIFFERENT lines, check distance
# Only keep pairs where distance < 100m (0.1km) and base names differ
hub_pairs = []
for i in range(len(stations)):
    for j in range(i+1, len(stations)):
        s1, s2 = stations[i], stations[j]
        if s1['line'] == s2['line']:
            continue  # same line, skip
        if s1['base'] == s2['base']:
            continue  # already same name, skip
        d = dk(s1['geom'], s2['geom'])
        if d < 0.1:  # within 100m
            hub_pairs.append((s1, s2, d))

# Group by proximity — stations at the same location form a hub
# Use union-find approach
parent = list(range(len(stations)))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(x, y):
    px, py = find(x), find(y)
    if px != py:
        parent[px] = py

for s1, s2, d in hub_pairs:
    union(s1['idx'], s2['idx'])

# Group stations by their root
groups = defaultdict(list)
for s in stations:
    groups[find(s['idx'])].append(s)

# Only keep groups with stations from different lines and different names
hub_list = []
for root, members in groups.items():
    lines = set(m['line'] for m in members)
    bases = set(m['base'] for m in members)
    if len(lines) < 2:
        continue  # single line
    if len(bases) == 1:
        continue  # all same name already
    
    # At least one pair must be within 100m
    has_close = False
    for i in range(len(members)):
        for j in range(i+1, len(members)):
            if members[i]['line'] != members[j]['line']:
                d = dk(members[i]['geom'], members[j]['geom'])
                if d < 0.1:
                    has_close = True
                    break
        if has_close:
            break
    if not has_close:
        continue
    
    # Sort by line then seq
    members.sort(key=lambda x: (x['line'], x['seq']))
    hub_list.append(members)

print(f"=== HUBS WITH MISMATCHED NAMES (stations <100m apart, different lines, different names) ===\n")
print(f"Total: {len(hub_list)} hubs\n")

for i, members in enumerate(hub_list, 1):
    # Center coordinate
    lat = sum(m['lat'] for m in members) / len(members)
    lon = sum(m['lon'] for m in members) / len(members)
    print(f"Hub #{i}  ({lat:.4f}, {lon:.4f})")
    for m in members:
        print(f"  {m['line']}{m['seq']:02d}  {m['name']:<35s}  ({m['lat']:.4f}, {m['lon']:.4f})")
    print()
