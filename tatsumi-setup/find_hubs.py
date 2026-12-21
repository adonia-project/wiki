import geopandas as gpd
import sys, math
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Load all three datasets
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_stations = gpd.read_file(metro_path)

private_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
private_stations = gpd.read_file(private_path, layer='Private Railways Stations')

# Get Okami Chuo for distance reference
okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

# Collect all stations into a unified list
all_stations = []

for _, row in or_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'OR',
        'geometry': row.geometry
    })

for _, row in metro_stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    # Strip line tags
    if '(' in name and ')' in name:
        import re
        name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', name)
    all_stations.append({
        'name': name,
        'line': str(row.get('station_id', '')).strip(),
        'system': 'Metro',
        'geometry': row.geometry
    })

for _, row in private_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'Private',
        'geometry': row.geometry
    })

print(f"  Total stations loaded: {len(all_stations)}")
print(f"    OR: {sum(1 for s in all_stations if s['system']=='OR')}")
print(f"    Metro: {sum(1 for s in all_stations if s['system']=='Metro')}")
print(f"    Private: {sum(1 for s in all_stations if s['system']=='Private')}")

# Group stations by location (within 500m = same hub)
THRESHOLD = 0.5  # km

hubs = []
visited = set()

for i, s1 in enumerate(all_stations):
    if i in visited:
        continue
    
    cluster = [s1]
    visited.add(i)
    
    for j, s2 in enumerate(all_stations):
        if j in visited:
            continue
        if dist_km(s1['geometry'], s2['geometry']) < THRESHOLD:
            cluster.append(s2)
            visited.add(j)
    
    # Count unique lines and systems
    lines = set(s['line'] for s in cluster)
    systems = set(s['system'] for s in cluster)
    names = set(s['name'] for s in cluster)
    
    if len(lines) >= 2:
        d_center = dist_km(s1['geometry'], okami_chuo) if okami_chuo else 0
        hubs.append({
            'lines': lines,
            'systems': systems,
            'names': names,
            'n_lines': len(lines),
            'n_systems': len(systems),
            'n_stations': len(cluster),
            'd_center': d_center,
            'geometry': s1['geometry'],
            'cluster': cluster
        })

# Sort by number of lines (descending)
hubs.sort(key=lambda x: (-x['n_lines'], x['d_center']))

print(f"\n=== BIGGEST HUBS IN METRO OKAMI ===\n")
print(f"  {'Hub':<30s} {'Lines':>5s} {'Systems':>7s} {'Dist':>5s}  {'Lines converging'}")
print(f"  {'-'*30} {'-'*5} {'-'*7} {'-'*5}  {'-'*60}")

for hub in hubs[:40]:
    # Get the most common name (or the OR/metro name)
    name = ''
    for s in hub['cluster']:
        if s['system'] in ('OR', 'Metro'):
            name = s['name']
            break
    if not name:
        name = list(hub['names'])[0]
    
    d = hub['d_center']
    lines_str = ', '.join(sorted(hub['lines']))
    sys_str = '+'.join(sorted(hub['systems']))
    
    print(f"  {name:<30s} {hub['n_lines']:>5d} {sys_str:>7s} {d:>5.1f}km  {lines_str}")

# Detailed breakdown for top 15
print(f"\n=== TOP 15 HUBS — DETAILED ===\n")
for hub in hubs[:15]:
    name = ''
    for s in hub['cluster']:
        if s['system'] in ('OR', 'Metro'):
            name = s['name']
            break
    if not name:
        name = list(hub['names'])[0]
    
    print(f"  {name} ({hub['n_lines']} lines, {hub['d_center']:.1f}km from Chuo)")
    for s in sorted(hub['cluster'], key=lambda x: (x['system'], x['line'])):
        print(f"    {s['system']:>8s}  {s['line']:40s}  {s['name']}")
    print()
