import geopandas as gpd
import pandas as pd
import sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
wiki_base = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data'

or_stations = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')
muns = gpd.read_file(f'{wiki_base}\\municipality_borders\\OK-01.gpkg')

ISLAND_NAMES = {'Chichijima','Hahajima','Ioto','Nishinoshima','Minamitorishima',
                'Mukojima','Ototojima','Anijima','Meijima','Imotojima',
                'Minamijima','Okinotorishima'}
muns_mainland = muns[~muns['Name'].isin(ISLAND_NAMES)].copy()

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

def safe_int(val, default=0):
    try:
        if pd.isna(val):
            return default
        return int(val)
    except:
        return default

# ============================================================
# STEP 1: NAME CLUSTERING CHECK
# Find all stations with the same base name but different suffixes
# and check if they're actually close together
# ============================================================

print("=" * 80)
print("STEP 1: NAME CLUSTERING CHECK")
print("=" * 80)

all_stations = []
for _, row in or_stations.iterrows():
    all_stations.append({'name': str(row.get('name_en', '')).strip(), 'line': str(row.get('line_name', '')).strip(), 'system': 'OR', 'geometry': row.geometry, 'seq': safe_int(row.get('sequence'))})
for _, row in metro_stations.iterrows():
    name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
    all_stations.append({'name': name, 'line': str(row.get('line_id', '')).strip(), 'system': 'Metro', 'geometry': row.geometry, 'seq': safe_int(row.get('sequence'))})
for _, row in private_stations.iterrows():
    all_stations.append({'name': str(row.get('name_en', '')).strip(), 'line': str(row.get('line_name', '')).strip(), 'system': 'Private', 'geometry': row.geometry, 'seq': safe_int(row.get('sequence'))})

# Extract base names (strip suffixes like -cho, -machi, -shi, -hara, -no, -nishi, -higashi, -kita, -minami, Hon-)
def base_name(name):
    """Strip common suffixes to get the base name."""
    if not name:
        return ''
    # Strip directional prefixes/suffixes
    for suffix in ['-cho', '-machi', '-shi', '-hara', '-no', '-sawa', '-nishi', '-higashi', '-kita', '-minami', '-gawa', '-ko', '-yama', '-dake']:
        if name.endswith(suffix) and len(name) > len(suffix) + 2:
            return name[:-len(suffix)]
    if name.startswith('Hon-') and len(name) > 5:
        return name[4:]
    return name

# Group by base name
base_groups = defaultdict(list)
for s in all_stations:
    bn = base_name(s['name'])
    if bn and len(bn) >= 3:
        base_groups[bn].append(s)

# Check which base names have stations spread far apart
print(f"\n  Checking base names for geographic clustering...\n")
print(f"  {'Base Name':<20s} {'Variants':>8s} {'Spread':>8s}  {'Stations'}")
print(f"  {'-'*20} {'-'*8} {'-'*8}  {'-'*60}")

problem_names = []
for bn in sorted(base_groups.keys()):
    group = base_groups[bn]
    if len(group) < 2:
        continue
    
    # Check if they share the same base name but have different full names
    full_names = set(s['name'] for s in group)
    if len(full_names) <= 1:
        continue  # All same name, no clustering issue
    
    # Calculate spread (max distance between any two stations)
    max_dist = 0
    for i, s1 in enumerate(group):
        for s2 in group[i+1:]:
            d = dist_km(s1['geometry'], s2['geometry'])
            if d > max_dist:
                max_dist = d
    
    # If spread > 5km, these are probably different places sharing a base name
    # If spread < 2km, they're clustered (same area, different suffixes)
    if max_dist > 3:
        variants = ', '.join(sorted(full_names))
        flag = '*** SCATTERED' if max_dist > 10 else '** SPREAD'
        print(f"  {bn:<20s} {len(full_names):>8d} {max_dist:>7.1f}km  {variants}")
        problem_names.append((bn, group, max_dist, full_names))

# Detailed look at problem names
print(f"\n  === SCATTERED NAME GROUPS (need renaming) ===\n")
for bn, group, spread, full_names in problem_names:
    if spread <= 10:
        continue
    print(f"  BASE: {bn} (spread: {spread:.1f}km)")
    for s in sorted(group, key=lambda x: dist_km(x['geometry'], okami_chuo) if okami_chuo else 0):
        d = dist_km(s['geometry'], okami_chuo) if okami_chuo else 0
        print(f"    {s['name']:<25s}  {s['system']:>7s}  {s['line']:<40s}  {d:.1f}km from Chuo")
    print()

# ============================================================
# STEP 2: HUB NAME MISMATCHES — FIX THEM
# ============================================================

print("=" * 80)
print("STEP 2: HUB NAME MISMATCHES — RENAMING")
print("=" * 80)

# Cluster stations within 500m
THRESHOLD = 0.5
visited = set()
clusters = []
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
    clusters.append(cluster)

# For each cluster with 2+ unique names, pick the "best" name and rename others
# Best name priority: OR/Metro name > Private name, shorter name > longer, 
# avoid generic suffixes

renames = []  # (station_ref, old_name, new_name)

for ci, cluster in enumerate(clusters):
    if len(cluster) < 2:
        continue
    
    names = [s['name'] for s in cluster]
    unique_names = set(names)
    if len(unique_names) <= 1:
        continue  # Already share a name
    
    d = dist_km(cluster[0]['geometry'], okami_chuo) if okami_chuo else 0
    
    # Pick the best name
    # Priority: OR name > Metro name > Private name
    # Then: shortest name > longer name
    # Avoid: names with "OR" prefix (artifact), names that are just line codes
    
    candidates = []
    for s in cluster:
        score = 0
        if s['system'] == 'OR':
            score += 100
        elif s['system'] == 'Metro':
            score += 80
        else:
            score += 40
        # Prefer shorter names
        score += max(0, 30 - len(s['name']))
        # Avoid names with "OR " prefix
        if s['name'].startswith('OR '):
            score -= 50
        # Avoid names that are just numbers/codes
        if re.match(r'^[A-Z]?\d+', s['name']):
            score -= 50
        # Prefer names without generic suffixes
        for suffix in ['-cho', '-machi', '-shi']:
            if s['name'].endswith(suffix):
                score -= 5
        candidates.append((score, s['name'], s))
    
    candidates.sort(key=lambda x: -x[0])
    best_name = candidates[0][1]
    
    # Rename stations that don't match
    to_rename = [s for s in cluster if s['name'] != best_name]
    
    if to_rename:
        print(f"\n  HUB at {d:.1f}km from Chuo — best name: '{best_name}'")
        for s in cluster:
            marker = '  -> RENAME' if s['name'] != best_name else '  (keep)'
            print(f"    {s['system']:>7s}  {s['line']:<40s}  {s['name']:<25s}{marker}")
        for s in to_rename:
            renames.append((s, s['name'], best_name))

print(f"\n  Total renames needed: {len(renames)}")

# ============================================================
# STEP 3: APPLY RENAMES TO SOURCE DATA
# ============================================================

print(f"\n" + "=" * 80)
print("STEP 3: APPLYING RENAMES")
print("=" * 80)

or_renamed = 0
metro_renamed = 0
private_renamed = 0

for s, old_name, new_name in renames:
    if s['system'] == 'OR':
        for idx, row in or_stations.iterrows():
            if row.geometry is not None and row.geometry.equals(s['geometry']):
                if str(row.get('name_en', '')).strip() == old_name:
                    or_stations.at[idx, 'name_en'] = new_name
                    or_renamed += 1
                    break
    elif s['system'] == 'Metro':
        for idx, row in metro_stations.iterrows():
            if row.geometry is not None and row.geometry.equals(s['geometry']):
                cur = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
                if cur == old_name:
                    # Preserve line code suffix if present
                    original = str(row.get('name_en', '')).strip()
                    suffix = re.search(r'\([A-Z]{1,2}\)$', original)
                    if suffix:
                        metro_stations.at[idx, 'name_en'] = new_name + ' ' + suffix.group()
                    else:
                        metro_stations.at[idx, 'name_en'] = new_name
                    metro_renamed += 1
                    break
    elif s['system'] == 'Private':
        for idx, row in private_stations.iterrows():
            if row.geometry is not None and row.geometry.equals(s['geometry']):
                if str(row.get('name_en', '')).strip() == old_name:
                    private_stations.at[idx, 'name_en'] = new_name
                    private_renamed += 1
                    break

print(f"  OR renamed: {or_renamed}")
print(f"  Metro renamed: {metro_renamed}")
print(f"  Private renamed: {private_renamed}")

# Save
or_stations.to_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations', driver='GPKG')
metro_stations.to_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
private_stations.to_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations', driver='GPKG')
print(f"  All saved")

# ============================================================
# STEP 4: SEQUENCE CHECK
# ============================================================

print(f"\n" + "=" * 80)
print("STEP 4: SEQUENCE CHECK")
print("=" * 80)

for system_name, gdf, line_col, seq_col in [
    ('OR', or_stations, 'line_name', 'sequence'),
    ('Metro', metro_stations, 'line_code', 'sequence'),
    ('Private', private_stations, 'line_name', 'sequence')
]:
    print(f"\n  --- {system_name} ---")
    lines = gdf[line_col].unique()
    for line in sorted(lines):
        line_stations = gdf[gdf[line_col] == line].copy()
        if len(line_stations) == 0:
            continue
        seqs = [safe_int(v) for v in line_stations[seq_col] if not pd.isna(v)]
        if not seqs:
            print(f"    {line}: no sequence data")
            continue
        min_s, max_s = min(seqs), max(seqs)
        expected = set(range(min_s, max_s + 1))
        actual = set(seqs)
        missing = expected - actual
        duplicates = [s for s in seqs if seqs.count(s) > 1]
        dup_set = set(duplicates)
        
        status = 'OK'
        if missing:
            status = f'MISSING: {sorted(missing)}'
        if dup_set:
            status += f'  DUPLICATES: {sorted(dup_set)}'
        
        print(f"    {line:45s}  {len(line_stations):>3d} stations  seq {min_s}-{max_s}  {status}")

# ============================================================
# STEP 5: SPECIFIC TOBE CHECK
# ============================================================

print(f"\n" + "=" * 80)
print("STEP 5: TOBE NAME CLUSTERING")
print("=" * 80)

tobe_stations = [s for s in all_stations if 'tobe' in s['name'].lower()]
print(f"\n  Stations with 'Tobe' in name: {len(tobe_stations)}")
for s in tobe_stations:
    d = dist_km(s['geometry'], okami_chuo) if okami_chuo else 0
    print(f"    {s['name']:<25s}  {s['system']:>7s}  {s['line']:<40s}  {d:.1f}km from Chuo  ({s['geometry'].x:.4f}, {s['geometry'].y:.4f})")

# Check Tobe municipality location
tobe_mun = None
for _, m in muns_mainland.iterrows():
    if str(m.get('Name', '')).strip() == 'Tobe':
        tobe_mun = m
        break
if tobe_mun:
    centroid = tobe_mun.geometry.centroid
    d = dist_km(centroid, okami_chuo) if okami_chuo else 0
    print(f"\n  Tobe municipality: centroid ({centroid.x:.4f}, {centroid.y:.4f}), {d:.1f}km from Chuo")
    print(f"  Population: {int(tobe_mun.get('Okaiken_Cities_Table_Population', 0)):,}")
