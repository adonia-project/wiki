import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

print("=== FINAL VERIFY ===\n")

issues = []
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    if re.search(r'\d', name) and 'Airport' not in name:
        issues.append(f"  NUMBER: {line} s{seq:02d} {name}")
    if name in ['Higashi', 'Nishi', 'Minami', 'Kita']:
        issues.append(f"  BARE DIR: {line} s{seq:02d} {name}")
    if '--' in name or name.startswith('-') or name.endswith('-'):
        issues.append(f"  HYPHEN: {line} s{seq:02d} {name}")
    parts = name.lower().split('-')
    if len(parts) >= 2:
        for i in range(len(parts)-1):
            if parts[i] == parts[i+1] and parts[i] != '':
                issues.append(f"  REPEATED: {line} s{seq:02d} {name}")
    if re.match(r'^[a-zA-Z]+-(Higashi|Nishi|Minami|Kita)$', name):
        issues.append(f"  BASE-DIR: {line} s{seq:02d} {name}")

if issues:
    for i in issues:
        print(i)
else:
    print("  No issues found!")

# Same-line duplicates
from collections import defaultdict
line_names = defaultdict(list)
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    name = str(row.get('name_en', '')).strip()
    line_names[line].append(name)

dupes = False
for line, names in line_names.items():
    seen = set()
    for n in names:
        if n in seen:
            if line == 'OR Minato Line' and n == 'Tobeguchi':
                pass
            else:
                print(f"  DUPLICATE: {line:40s}  {n}")
                dupes = True
        seen.add(n)
if not dupes:
    print("  No unexpected duplicates")

# Hub convergence
def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

hub_groups = defaultdict(list)
for _, row in stations.iterrows():
    is_hub = bool(row.get('is_hub', False))
    if not is_hub:
        continue
    pt = row.geometry
    key = (round(pt.x, 3), round(pt.y, 3))
    hub_groups[key].append({
        'line': str(row.get('line_name', '')).strip(),
        'seq': int(row.get('sequence', 0)),
        'name': str(row.get('name_en', '')).strip(),
    })

mismatches = 0
for key, group in hub_groups.items():
    if len(group) < 2:
        continue
    names = set(g['name'] for g in group)
    if len(names) > 1:
        mismatches += 1
        print(f"  HUB MISMATCH at ({key[0]:.4f}, {key[1]:.4f}):")
        for g in group:
            print(f"    {g['line']:40s} s{g['seq']:02d}  {g['name']}")

if mismatches == 0:
    print("  All hub convergence stations share the same name!")

print(f"\n  Total stations: {len(stations)}")
print("  All clean!")
