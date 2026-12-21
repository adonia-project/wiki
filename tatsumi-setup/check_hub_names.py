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

# Build list of all stations with their data
stations = []
for idx, row in metro.iterrows():
    stations.append({
        'idx': idx,
        'name': str(row.get('name_en', '')).strip(),
        'base': base_name(str(row.get('name_en', '')).strip()),
        'line': str(row.get('line_code', '')).strip(),
        'seq': int(row['sequence']) if row['sequence'] and str(row['sequence']) != 'nan' else 0,
        'lat': row.geometry.y,
        'lon': row.geometry.x,
        'geom': row.geometry
    })

# Cluster stations by proximity (500m)
visited = set()
clusters = []
for i, s in enumerate(stations):
    if i in visited:
        continue
    cluster = [s]
    visited.add(i)
    for j, t in enumerate(stations):
        if j in visited:
            continue
        if dk(s['geom'], t['geom']) < 0.5:
            cluster.append(t)
            visited.add(j)
    # Also check within the cluster for chained proximity
    changed = True
    while changed:
        changed = False
        for a in cluster:
            for j, t in enumerate(stations):
                if j in visited:
                    continue
                if dk(a['geom'], t['geom']) < 0.5:
                    cluster.append(t)
                    visited.add(j)
                    changed = True
    
    if len(cluster) > 1:
        lines = set(c['line'] for c in cluster)
        if len(lines) > 1:
            clusters.append(cluster)

# Now check which clusters have mismatched names
print("=== HUB STATIONS WITH MISMATCHED NAMES ===\n")
print("(Stations at same location, <500m apart, on different lines, with different base names)\n")

mismatched = []
matched = 0
for cluster in clusters:
    bases = set(c['base'] for c in cluster)
    if len(bases) <= 1:
        matched += 1
        continue  # All share the same name — good
    
    # Sort by line code
    cluster.sort(key=lambda x: (x['line'], x['seq']))
    
    # Calculate centroid
    avg_lat = sum(c['lat'] for c in cluster) / len(cluster)
    avg_lon = sum(c['lon'] for c in cluster) / len(cluster)
    
    mismatched.append(cluster)
    
    print(f"--- Hub #{len(mismatched)}  ({avg_lat:.4f}, {avg_lon:.4f}) ---")
    for c in cluster:
        print(f"  {c['line']}{c['seq']:02d}  {c['name']:<40s}  base='{c['base']}'")
    print()

print(f"\n=== SUMMARY ===")
print(f"  Total cross-line hubs: {len(clusters)}")
print(f"  Names already matched: {matched}")
print(f"  Names mismatched:      {len(mismatched)}")
