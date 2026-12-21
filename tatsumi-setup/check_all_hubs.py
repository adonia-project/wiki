import geopandas as gpd
import sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

def dk(p1, p2):
    dx=(p1.x-p2.x)*106.5; dy=(p1.y-p2.y)*111.0
    return math.sqrt(dx*dx+dy*dy)

def base_name(n):
    return re.sub(r'\s*\([A-Z]{1,2}\)$', '', n).strip()

# Load all three
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')

# Add system label
metro['system'] = 'Metro'
priv['system'] = 'Priv'
or_s['system'] = 'OR'

# Normalize columns
def normalize(gdf, sys_label):
    rows = []
    for _, r in gdf.iterrows():
        name = str(r.get('name_en', '')).strip()
        if 'line_code' in gdf.columns:
            lc = str(r.get('line_code', '')).strip()
        elif 'line_name' in gdf.columns:
            lc = str(r.get('line_name', '')).strip()
        else:
            lc = '?'
        seq = r.get('sequence', '')
        rows.append({
            'name': name,
            'base': base_name(name),
            'line': lc,
            'seq': seq,
            'system': sys_label,
            'geom': r.geometry
        })
    return rows

all_stations = []
for _, r in metro.iterrows():
    all_stations.append({
        'name': str(r.get('name_en', '')).strip(),
        'base': base_name(str(r.get('name_en', ''))),
        'line': str(r.get('line_code', '')).strip(),
        'seq': r.get('sequence', ''),
        'system': 'Metro',
        'geom': r.geometry
    })
for _, r in priv.iterrows():
    all_stations.append({
        'name': str(r.get('name_en', '')).strip(),
        'base': base_name(str(r.get('name_en', ''))),
        'line': str(r.get('line_name', r.get('line_code', ''))).strip(),
        'seq': r.get('sequence', ''),
        'system': 'Priv',
        'geom': r.geometry
    })
for _, r in or_s.iterrows():
    all_stations.append({
        'name': str(r.get('name_en', '')).strip(),
        'base': base_name(str(r.get('name_en', ''))),
        'line': str(r.get('line_name', '')).strip(),
        'seq': r.get('sequence', ''),
        'system': 'OR',
        'geom': r.geometry
    })

# Find all pairs <100m apart, different lines, different base names
print("=== CROSS-SYSTEM HUB MISMATCHES (<100m, different lines, different names) ===\n")
hubs = []
used = set()
for i in range(len(all_stations)):
    for j in range(i+1, len(all_stations)):
        a, b = all_stations[i], all_stations[j]
        if a['line'] == b['line']:
            continue
        d = dk(a['geom'], b['geom'])
        if d > 0.1:
            continue
        if a['base'] == b['base']:
            continue
        # Check if this pair is already in a hub
        key = (i, j)
        if key in used:
            continue
        used.add(key)
        hubs.append((a, b, d))

# Group by proximity - merge nearby pairs
hubs_sorted = sorted(hubs, key=lambda x: x[2])
merged = []
used_hubs = set()
for a, b, d in hubs_sorted:
    found_group = False
    for gi, group in enumerate(merged):
        for member in group:
            if dk(a['geom'], member['geom']) < 0.1 or dk(b['geom'], member['geom']) < 0.1:
                group.append(a)
                group.append(b)
                found_group = True
                break
        if found_group:
            break
    if not found_group:
        merged.append([a, b])

# Deduplicate members in each group
for gi, group in enumerate(merged):
    seen = set()
    unique = []
    for m in group:
        mid = (m['system'], m['line'], m['seq'])
        if mid not in seen:
            seen.add(mid)
            unique.append(m)
    merged[gi] = unique

# Print hubs with mismatched names (cross-system)
hub_num = 0
for group in merged:
    # Get all unique base names
    bases = set(m['base'] for m in group)
    if len(bases) < 2:
        continue  # All same base name, no mismatch
    hub_num += 1
    
    # Get centroid
    cx = sum(m['geom'].x for m in group) / len(group)
    cy = sum(m['geom'].y for m in group) / len(group)
    
    print(f"Hub #{hub_num}  ({cy:.4f}, {cx:.4f})")
    for m in sorted(group, key=lambda x: (x['system'], x['line'], x['seq'])):
        seq = m['seq']
        print(f"  {m['system']:>4}  {m['line']:<20s} seq={str(seq):<5s} {m['name']}")
    print()

print(f"\nTotal cross-system hub mismatches: {hub_num}")
