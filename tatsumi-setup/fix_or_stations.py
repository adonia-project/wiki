import geopandas as gpd
from shapely.geometry import Point
from shapely.ops import nearest_points
from collections import defaultdict
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Read OR stations v3
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v3.gpkg'
stations = gpd.read_file(stations_path, layer='OR Stations')

# Read OR lines
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\Okami City Netwrok.gpkg'
or_lines = gpd.read_file(or_path, layer='Okami City Netwrok')

okami_chuo = Point(158.2398, -16.7422)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

# Build line geometry lookup
line_geoms = defaultdict(list)
for _, row in or_lines.iterrows():
    name = str(row.get('Line Name', '')).strip()
    geom = row.geometry
    if geom and geom.geom_type == 'LineString':
        line_geoms[name].append(geom)

# ============================================================
# STEP 1: Merge cross-line stations within 500m to same point
# Snap both to the midpoint (or to the station closer to Okami Chuo)
# ============================================================
print("=== STEP 1: MERGING CROSS-LINE STATIONS ===\n")

station_list = [(idx, row) for idx, row in stations.iterrows()]
merged_count = 0

# Find all pairs within 500m on different lines
pairs_to_merge = []
for i in range(len(station_list)):
    idx1, s1 = station_list[i]
    name1 = str(s1.get('line_name', '')).strip()
    pt1 = s1.geometry
    for j in range(i+1, len(station_list)):
        idx2, s2 = station_list[j]
        name2 = str(s2.get('line_name', '')).strip()
        if name1 == name2:
            continue
        d = dist_km(pt1, s2.geometry)
        if d < 0.5:
            pairs_to_merge.append((idx1, idx2, d, name1, name2))

# Group: stations that should share the same point
# Use union-find to group stations that are within 500m of each other
parent = {}
def find(x):
    if x not in parent:
        parent[x] = x
    if parent[x] != x:
        parent[x] = find(parent[x])
    return parent[x]

def union(x, y):
    px, py = find(x), find(y)
    if px != py:
        parent[px] = py

for idx1, idx2, d, n1, n2 in pairs_to_merge:
    union(idx1, idx2)

# Group by parent
groups = defaultdict(list)
for idx, row in station_list:
    groups[find(idx)].append((idx, row))

# For each group with multiple stations, snap all to the same point
# Use the point closest to Okami Chuo as the anchor
merge_groups = 0
for group_id, group in groups.items():
    if len(group) < 2:
        continue
    
    # Find the point closest to Okami Chuo
    best_pt = None
    best_d = float('inf')
    for idx, row in group:
        d = dist_km(row.geometry, okami_chuo)
        if d < best_d:
            best_d = d
            best_pt = row.geometry
    
    # Snap all stations in the group to the same point
    for idx, row in group:
        if dist_km(row.geometry, best_pt) > 0.001:
            stations.at[idx, 'geometry'] = best_pt
    
    merge_groups += 1
    names = set(str(r.get('line_name', '')).strip() for _, r in group)
    print(f"  Merged {len(group)} stations ({', '.join(sorted(names))}) at ({best_pt.x:.4f},{best_pt.y:.4f})")

print(f"\n  Total merge groups: {merge_groups}")
print(f"  Total pairs merged: {len(pairs_to_merge)}")

# ============================================================
# STEP 2: Remove stations too close on same line (< 1.2km)
# Keep the one closer to a hub or closer to Okami Chuo
# ============================================================
print("\n=== STEP 2: REMOVING TOO-CLOSE STATIONS ON SAME LINE ===\n")

line_groups = defaultdict(list)
for idx, row in stations.iterrows():
    line_groups[str(row.get('line_name', '')).strip()].append((idx, row))

remove_indices = []

for line_name, stns in line_groups.items():
    stns_sorted = sorted(stns, key=lambda x: int(x[1].get('sequence', 0)))
    
    i = 0
    while i < len(stns_sorted) - 1:
        idx1, s1 = stns_sorted[i]
        idx2, s2 = stns_sorted[i + 1]
        d = dist_km(s1.geometry, s2.geometry)
        
        if d < 1.2:
            # Keep the one that's a hub, or closer to Okami Chuo
            is_hub1 = bool(s1.get('is_hub', False))
            is_hub2 = bool(s2.get('is_hub', False))
            d1 = dist_km(s1.geometry, okami_chuo)
            d2 = dist_km(s2.geometry, okami_chuo)
            
            if is_hub1 and not is_hub2:
                remove_idx = idx2
                remove_reason = f"keep hub s{int(s1['sequence']):02d}"
                stns_sorted.pop(i + 1)
            elif is_hub2 and not is_hub1:
                remove_idx = idx1
                remove_reason = f"keep hub s{int(s2['sequence']):02d}"
                stns_sorted.pop(i)
            elif d1 <= d2:
                remove_idx = idx2
                remove_reason = f"keep closer-to-chuo s{int(s1['sequence']):02d}"
                stns_sorted.pop(i + 1)
            else:
                remove_idx = idx1
                remove_reason = f"keep closer-to-chuo s{int(s2['sequence']):02d}"
                stns_sorted.pop(i)
            
            remove_indices.append(remove_idx)
            print(f"  {line_name:40s}  removed s{int(s1['sequence']):02d}<-s{int(s2['sequence']):02d} (d={d:.2f}km) {remove_reason}")
        else:
            i += 1

print(f"\n  Total removed: {len(remove_indices)}")

# Remove the stations
stations = stations.drop(index=remove_indices).reset_index(drop=True)

# ============================================================
# STEP 3: Renumber sequences on each line (continuous)
# ============================================================
print("\n=== STEP 3: RENUMBERING SEQUENCES ===\n")

for line_name in sorted(stations['line_name'].unique()):
    mask = stations['line_name'] == line_name
    line_stations = stations[mask].sort_values('dist_from_chuo_km')
    
    # For the loop line, start from Okami Chuo and go around
    if 'Loop' in line_name:
        # Sort by distance from Okami Chuo, but start at 0
        line_stations = line_stations.sort_values('dist_from_chuo_km')
    
    new_seq = 1
    for idx in line_stations.index:
        stations.at[idx, 'sequence'] = new_seq
        new_seq += 1
    
    print(f"  {line_name:40s}  {new_seq - 1} stations renumbered")

# ============================================================
# STEP 4: Update or_interchange field based on actual proximity
# ============================================================
print("\n=== STEP 4: UPDATING OR INTERCHANGE FIELDS ===\n")

updated_count = 0
for idx, row in stations.iterrows():
    pt = row.geometry
    line_name = str(row.get('line_name', '')).strip()
    
    # Find all OR stations on different lines within 500m
    nearby_lines = set()
    for idx2, row2 in stations.iterrows():
        name2 = str(row2.get('line_name', '')).strip()
        if name2 == line_name:
            continue
        if idx2 == idx:
            continue
        if dist_km(pt, row2.geometry) < 0.5:
            nearby_lines.add(name2)
    
    new_ic = '; '.join(sorted(nearby_lines))
    old_ic = str(row.get('or_interchange', '')).strip()
    
    if new_ic != old_ic:
        stations.at[idx, 'or_interchange'] = new_ic
        updated_count += 1

print(f"  Updated {updated_count} interchange fields")

# ============================================================
# STEP 5: Update is_hub field
# ============================================================
print("\n=== STEP 5: UPDATING HUB FLAGS ===\n")

for idx, row in stations.iterrows():
    has_or_ic = bool(str(row.get('or_interchange', '')).strip())
    has_metro_ic = bool(str(row.get('metro_interchange', '')).strip())
    has_shinkansen = bool(str(row.get('shinkansen_interchange', '')).strip())
    is_hub = has_or_ic or has_metro_ic or has_shinkansen
    stations.at[idx, 'is_hub'] = is_hub

hub_count = len(stations[stations['is_hub'] == True])
print(f"  Hub stations: {hub_count}")

# ============================================================
# SAVE
# ============================================================
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v4.gpkg'
stations.to_file(output_path, layer='OR Stations', driver='GPKG')
print(f"\nSaved to: {output_path}")
print(f"  {len(stations)} stations")

# Final verification
print("\n=== FINAL VERIFICATION ===")
print("\n  Stations by line:")
for line_name in sorted(stations['line_name'].unique()):
    count = len(stations[stations['line_name'] == line_name])
    hubs = len(stations[(stations['line_name'] == line_name) & (stations['is_hub'] == True)])
    print(f"    {line_name:40s}  {count:3d} stations  ({hubs} hubs)")

# Check spacing again
print("\n  Spacing check:")
issues = 0
for line_name in sorted(stations['line_name'].unique()):
    stns = stations[stations['line_name'] == line_name].sort_values('sequence')
    prev_pt = None
    for _, row in stns.iterrows():
        if prev_pt:
            d = dist_km(prev_pt, row.geometry)
            if d < 1.2:
                issues += 1
                print(f"    {line_name:40s}  STILL CLOSE: d={d:.2f}km")
        prev_pt = row.geometry

if issues == 0:
    print("    All spacing OK (>= 1.2km)")
