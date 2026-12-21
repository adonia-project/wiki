import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Minato s05 and s07 are at the exact same position (158.3260, -16.7690)
# Both are hubs with or_ic=OR Main Line
# They are the same physical station — s07 should match s05's name "Tobeguchi"
# The same-line duplicate is OK because they represent the same station at a convergence point

for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if line == 'OR Minato Line' and seq == 7:
        old_name = str(row.get('name_en', '')).strip()
        stations.at[idx, 'name_en'] = 'Tobeguchi'
        stations.at[idx, 'name_jp'] = '砥部口'
        print(f"  Minato s07: {old_name} -> Tobeguchi (砥部口)  [same station as s05, same position]")

# Final verification
print("\n=== FINAL CHECKS ===")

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
            # Only OK if it's the Minato Line Tobeguchi (same position)
            if line == 'OR Minato Line' and n == 'Tobeguchi':
                print(f"  EXPECTED DUPLICATE: {line:40s}  {n}  (same station, same position)")
            else:
                print(f"  DUPLICATE: {line:40s}  {n}")
                dupes = True
        seen.add(n)
if not dupes:
    print("  No unexpected duplicates on any line")

# Hub convergence mismatch check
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
        print(f"\n  *** MISMATCH at ({key[0]:.4f}, {key[1]:.4f}):")
        for g in group:
            print(f"    {g['line']:40s} s{g['seq']:02d}  {g['name']}")

if mismatches == 0:
    print("  All hub convergence stations share the same name!")

# Cross-line duplicates at different positions
name_to_stations = defaultdict(list)
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    name_to_stations[name].append((line, row.geometry))

cross_problems = 0
for name in sorted(name_to_stations.keys()):
    entries = name_to_stations[name]
    if len(entries) < 2:
        continue
    lines = set(e[0] for e in entries)
    if len(lines) < 2:
        continue
    all_same = True
    for i in range(len(entries)):
        for j in range(i+1, len(entries)):
            d = dist_km(entries[i][1], entries[j][1])
            if d > 0.5:
                all_same = False
    if not all_same:
        cross_problems += 1
        for line, pt in entries:
            print(f"  CROSS-LINE: {name:28s}  {line:40s}  ({pt.x:.4f}, {pt.y:.4f})")

if cross_problems == 0:
    print("  All cross-line duplicates at same position (OK)")

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
