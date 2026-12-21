import geopandas as gpd
import pandas as pd
import sys, math, re
from shapely.geometry import Point
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(stations_path)

# ============================================================
# IDENTIFY ORIGINAL vs GENERATED STATIONS
# ============================================================

# Original station IDs (the 205 Carl created before auto-generation)
original_ids = set()
for prefix, count in [('M', 42), ('Z', 60), ('T', 34), ('A', 20), ('B', 24), ('K', 16)]:
    for i in range(1, count + 1):
        original_ids.add(f"{prefix}{i:02d}")
# C01, S01-S04, I01-I04
original_ids.add('C01')
for i in range(1, 5):
    original_ids.add(f"S{i:02d}")
    original_ids.add(f"I{i:02d}")

def is_original(sid):
    sid = str(sid).strip()
    return sid in original_ids

stations['is_original'] = stations['station_id'].apply(is_original)
print(f"Total: {len(stations)} ({stations['is_original'].sum()} original, {(~stations['is_original']).sum()} generated)")

# ============================================================
# 1. MERGE STATIONS TOO CLOSE TO INTERSECTIONS
# ============================================================

print("\n=== MERGING CLOSE STATIONS ===")

# Find all pairs of stations from different lines within 250m (~0.00225 deg)
merge_threshold = 0.0025  # ~250m
clusters = []
used = set()

# Build adjacency
station_list = list(stations.iterrows())
for i, (idx1, s1) in enumerate(station_list):
    if idx1 in used:
        continue
    lc1 = str(s1.get('line_code', '')).strip()
    cluster = [idx1]
    for j, (idx2, s2) in enumerate(station_list):
        if idx2 == idx1 or idx2 in used:
            continue
        lc2 = str(s2.get('line_code', '')).strip()
        if lc1 == lc2:
            continue
        if s1.geometry.distance(s2.geometry) < merge_threshold:
            cluster.append(idx2)
    if len(cluster) > 1:
        clusters.append(cluster)
        for c in cluster:
            used.add(c)

# For each cluster, pick the best name and merge
merged_count = 0
removed_indices = []

for cluster in clusters:
    cluster_stations = stations.loc[cluster]
    
    # Sort: originals first, then by sequence
    originals = cluster_stations[cluster_stations['is_original']]
    generated = cluster_stations[~cluster_stations['is_original']]
    
    if len(originals) > 0:
        # Use the first original's name for all stations in the cluster
        best_name_en = originals.iloc[0]['name_en']
        best_name_jp = originals.iloc[0]['name_jp']
    else:
        # All generated — pick the shortest/most sensible name
        best = cluster_stations.iloc[0]
        best_name_en = best['name_en']
        best_name_jp = best['name_jp']
    
    # Keep one station per line in the cluster
    lines_in_cluster = {}
    for idx in cluster:
        row = stations.loc[idx]
        lc = str(row.get('line_code', '')).strip()
        if lc not in lines_in_cluster:
            # Keep the first station on this line
            lines_in_cluster[lc] = idx
        else:
            # This is a duplicate on the same line — remove it
            removed_indices.append(idx)
    
    # Update names for all kept stations
    for lc, idx in lines_in_cluster.items():
        old_name = stations.at[idx, 'name_en']
        if old_name != best_name_en:
            print(f"  MERGE: {stations.at[idx, 'station_id']} '{old_name}' -> '{best_name_en}' (line {lc})")
            stations.at[idx, 'name_en'] = best_name_en
            stations.at[idx, 'name_jp'] = best_name_jp
            merged_count += 1

stations = stations.drop(removed_indices).reset_index(drop=True)
print(f"Merged {merged_count} stations, removed {len(removed_indices)} duplicates")

# ============================================================
# 2. AUDIT DIRECTION NAMES
# ============================================================

print("\n=== DIRECTION NAME AUDIT ===")

# Build a lookup of station positions by base name
station_positions = {}
for _, row in stations.iterrows():
    name = str(row.get('name_en', ''))
    station_positions[name] = (row.geometry.x, row.geometry.y)

direction_prefixes = {
    'Higashi': ('東', 'east'),
    'Nishi': ('西', 'west'),
    'Minami': ('南', 'south'),
    'Kita': ('北', 'north'),
    'Kami': ('上', 'up/north'),
    'Shimo': ('下', 'down/south'),
    'Naka': ('中', 'center'),
    'Shin': ('新', 'new'),
}

direction_issues = []
for _, row in stations.iterrows():
    name_en = str(row.get('name_en', ''))
    is_orig = row.get('is_original', False)
    
    for prefix, (jp, direction) in direction_prefixes.items():
        if name_en.startswith(prefix + '-'):
            base_name = name_en[len(prefix)+1:]
            # Check if base station exists
            if base_name in station_positions:
                base_x, base_y = station_positions[base_name]
                my_x, my_y = row.geometry.x, row.geometry.y
                
                dx = my_x - base_x  # positive = east
                dy = my_y - base_y  # positive = south (lat decreases southward in S hemisphere)
                # Actually in S hemisphere, higher lat = more negative = north
                # So dy > 0 means more south, dy < 0 means more north
                # Wait, lat is negative. More negative = more south.
                # dy = my_y - base_y. If my_y < base_y (more negative), I'm south. dy < 0 = south.
                # If my_y > base_y (less negative), I'm north. dy > 0 = north.
                
                problems = []
                if prefix == 'Higashi' and dx < 0:
                    problems.append(f"named East but is {abs(dx)*111:.1f}km WEST of {base_name}")
                elif prefix == 'Nishi' and dx > 0:
                    problems.append(f"named West but is {dx*111:.1f}km EAST of {base_name}")
                elif prefix == 'Minami' and dy > 0:
                    problems.append(f"named South but is {dy*111:.1f}km NORTH of {base_name}")
                elif prefix == 'Kita' and dy < 0:
                    problems.append(f"named North but is {abs(dy)*111:.1f}km SOUTH of {base_name}")
                elif prefix == 'Kami' and dy > 0:
                    problems.append(f"named Upper but is LOWER (south) than {base_name}")
                elif prefix == 'Shimo' and dy < 0:
                    problems.append(f"named Lower but is HIGHER (north) than {base_name}")
                
                if problems:
                    flag = "ORIG" if is_orig else "GEN"
                    direction_issues.append((row['station_id'], name_en, problems[0], flag))

if direction_issues:
    for sid, name, issue, flag in direction_issues:
        print(f"  [{flag}] {sid} {name}: {issue}")
    print(f"\n  {len(direction_issues)} direction issues found")
else:
    print("  No direction issues found")

# ============================================================
# 3. FLAG PROBLEMATIC NAMES
# ============================================================

print("\n=== NAME AUDIT ===")

# Check for:
# - "Intersection" in name (hub stations that got merged)
# - Very long compound names
# - "Unknown" in name
# - Duplicate names on same line
# - Names that don't make sense

name_issues = []

for _, row in stations.iterrows():
    name_en = str(row.get('name_en', ''))
    sid = str(row.get('station_id', ''))
    is_orig = row.get('is_original', False)
    flag = "ORIG" if is_orig else "GEN"
    
    if 'Intersection' in name_en:
        name_issues.append((sid, name_en, "hub intersection name needs proper name", flag))
    if 'Unknown' in name_en:
        name_issues.append((sid, name_en, "contains 'Unknown'", flag))
    if len(name_en.split('-')) > 3:
        name_issues.append((sid, name_en, "very long compound name", flag))
    if name_en.startswith('C-') or name_en.endswith('-End'):
        name_issues.append((sid, name_en, "terminus placeholder name", flag))

# Check for duplicate names on the same line
for lc in stations['line_code'].astype(str).str.strip().unique():
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    name_counts = line_st['name_en'].value_counts()
    for name, count in name_counts.items():
        if count > 1:
            name_issues.append((lc, name, f"duplicate name on line {lc} ({count}x)", "DUP"))

if name_issues:
    for sid, name, issue, flag in name_issues:
        print(f"  [{flag}] {sid} {name}: {issue}")
    print(f"\n  {len(name_issues)} name issues found")
else:
    print("  No name issues found")

# ============================================================
# 4. PRINT FULL LINE-BY-LINE AUDIT
# ============================================================

print("\n=== FULL LINE AUDIT ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    print(f"\n--- Line {lc} ({len(line_st)} stations) ---")
    for _, row in line_st.iterrows():
        flag = "*" if row.get('is_original', False) else " "
        issues = []
        name = str(row.get('name_en', ''))
        # Check direction
        for prefix in direction_prefixes:
            if name.startswith(prefix + '-'):
                base = name[len(prefix)+1:]
                if base in station_positions:
                    bx, by = station_positions[base]
                    mx, my = row.geometry.x, row.geometry.y
                    if prefix == 'Higashi' and mx < bx: issues.append("dir?")
                    elif prefix == 'Nishi' and mx > bx: issues.append("dir?")
                    elif prefix == 'Minami' and my > by: issues.append("dir?")
                    elif prefix == 'Kita' and my < by: issues.append("dir?")
        if 'Intersection' in name: issues.append("hub?")
        if 'Unknown' in name: issues.append("unk?")
        if len(name.split('-')) > 3: issues.append("long?")
        
        issue_str = f"  [{', '.join(issues)}]" if issues else ""
        ward = str(row.get('ward', ''))[:8]
        print(f"  {flag} {row['station_id']:>6} {row['sequence']:>5.0f}  {name:<40} {ward}{issue_str}")

# ============================================================
# SAVE
# ============================================================

stations = stations.drop(columns=['is_original'])
stations.to_file(stations_path, driver='GPKG')
print(f"\n=== SAVED {len(stations)} stations ===")
