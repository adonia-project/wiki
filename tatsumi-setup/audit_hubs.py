import geopandas as gpd
from shapely.geometry import Point
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

# Find all hub stations
hubs = []
for idx, row in stations.iterrows():
    is_hub = bool(row.get('is_hub', False))
    if is_hub:
        name = str(row.get('name_en', '')).strip()
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        or_ic = str(row.get('or_interchange', '')).strip()
        metro_ic = str(row.get('metro_interchange', '')).strip()
        shinkansen_ic = str(row.get('shinkansen_interchange', '')).strip()
        pt = row.geometry
        hubs.append({
            'idx': idx, 'name': name, 'line': line, 'seq': seq,
            'or_ic': or_ic, 'metro_ic': metro_ic, 'shinkansen_ic': shinkansen_ic,
            'pt': pt, 'lon': pt.x, 'lat': pt.y,
        })

print(f"=== ALL HUB STATIONS ({len(hubs)} hubs) ===\n")

# Group hubs by position (within 500m of each other)
# These are convergence points — stations at the same position should share the same name
position_groups = []
used = set()
for i, h in enumerate(hubs):
    if i in used:
        continue
    group = [h]
    used.add(i)
    for j, h2 in enumerate(hubs):
        if j in used:
            continue
        if dist_km(h['pt'], h2['pt']) < 0.5:
            group.append(h2)
            used.add(j)
    position_groups.append(group)

print(f"=== CONVERGENCE GROUPS (stations at same position) ===\n")
problems = []
for gi, group in enumerate(position_groups):
    if len(group) < 2:
        continue  # Single hub, no convergence to check
    
    names = set(g['name'] for g in group)
    lines = [g['line'] for g in group]
    
    all_same = len(names) == 1
    
    print(f"  Group {gi+1}: {len(group)} stations at ({group[0]['lon']:.4f}, {group[0]['lat']:.4f})")
    for g in group:
        flag = " *** MISMATCH ***" if not all_same else ""
        print(f"    {g['line']:40s} s{g['seq']:02d}  {g['name']:28s}  or_ic={g['or_ic']}{flag}")
    
    if not all_same:
        problems.append(group)
    print()

# Also check: hubs that are close together (within 2km) but have different names
# These might be convergence points that should share a name
print(f"\n=== CLOSE HUBS (within 2km, different names) ===\n")
close_problems = []
for i, h1 in enumerate(hubs):
    for j, h2 in enumerate(hubs):
        if j <= i:
            continue
        d = dist_km(h1['pt'], h2['pt'])
        if d < 2.0 and d > 0.5:  # Between 500m and 2km
            if h1['name'] != h2['name']:
                # Check if they share an OR interchange
                # If h1's or_ic mentions h2's line, or vice versa, they're related
                print(f"  {h1['line']:40s} s{h1['seq']:02d}  {h1['name']:28s}  ({h1['lon']:.4f}, {h1['lat']:.4f})")
                print(f"  {h2['line']:40s} s{h2['seq']:02d}  {h2['name']:28s}  ({h2['lon']:.4f}, {h2['lat']:.4f})")
                print(f"    Distance: {d:.2f}km")
                print(f"    h1 or_ic: {h1['or_ic']}")
                print(f"    h2 or_ic: {h2['or_ic']}")
                print()
                close_problems.append((h1, h2, d))

# Also check: stations with similar base names near each other
# e.g., "Iyo" and "Kita-Iyo" within a few km
print(f"\n=== SIMILAR NAME STATIONS NEAR EACH OTHER ===\n")
import re
for i, h1 in enumerate(hubs):
    for j, h2 in enumerate(hubs):
        if j <= i:
            continue
        d = dist_km(h1['pt'], h2['pt'])
        if d < 5.0:
            # Check if one name is a substring/directional variant of the other
            n1 = h1['name'].lower()
            n2 = h2['name'].lower()
            # Strip directional prefixes
            base1 = re.sub(r'^(higashi|nishi|minami|kita)-', '', n1)
            base2 = re.sub(r'^(higashi|nishi|minami|kita)-', '', n2)
            if base1 == base2 and n1 != n2:
                print(f"  {h1['line']:40s} s{h1['seq']:02d}  {h1['name']:28s}  ({h1['lon']:.4f}, {h1['lat']:.4f})")
                print(f"  {h2['line']:40s} s{h2['seq']:02d}  {h2['name']:28s}  ({h2['lon']:.4f}, {h2['lat']:.4f})")
                print(f"    Distance: {d:.2f}km  — same base name '{base1}' with different direction")
                print()

print(f"\n=== SUMMARY ===")
print(f"  Total hubs: {len(hubs)}")
print(f"  Convergence groups (same position): {len([g for g in position_groups if len(g) >= 2])}")
print(f"  Name mismatches at same position: {len(problems)}")
print(f"  Close hubs with different names (<2km): {len(close_problems)}")
