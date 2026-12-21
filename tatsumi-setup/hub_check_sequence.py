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

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

# ============================================================
# STEP 1: HUB CHECK — find stations within 500m that should share names
# ============================================================

print("=" * 80)
print("STEP 1: HUB CHECK — STATIONS WITHIN 500m THAT DON'T SHARE NAMES")
print("=" * 80)

# Build all station list
all_stations = []
for _, row in or_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'OR',
        'geometry': row.geometry,
        'seq': int(row.get('sequence', 0) or 0) if pd.notna(row.get('sequence')) else 0 if pd.notna(row.get('sequence')) else 0
    })
for _, row in metro_stations.iterrows():
    name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
    all_stations.append({
        'name': name,
        'line': str(row.get('line_id', '')).strip(),
        'system': 'Metro',
        'geometry': row.geometry,
        'seq': int(row.get('sequence', 0) or 0) if pd.notna(row.get('sequence')) else 0 if pd.notna(row.get('sequence')) else 0
    })
for _, row in private_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'Private',
        'geometry': row.geometry,
        'seq': int(row.get('sequence', 0) or 0) if pd.notna(row.get('sequence')) else 0 if pd.notna(row.get('sequence')) else 0
    })
for _, row in metro_stations.iterrows():
    name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
    all_stations.append({
        'name': name,
        'line': str(row.get('line_id', '')).strip(),
        'system': 'Metro',
        'geometry': row.geometry,
        'seq': int(row.get('station_seq', 0) or 0)
    })
for _, row in private_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'Private',
        'geometry': row.geometry,
        'seq': int(row.get('sequence', 0) or 0) if pd.notna(row.get('sequence')) else 0
    })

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

# Find clusters where stations don't share a name
print(f"\n  Clusters with mismatched names (within 500m):\n")
mismatch_count = 0
for cluster in clusters:
    if len(cluster) < 2:
        continue
    names = set(s['name'] for s in cluster)
    if len(names) > 1:
        lines = set(s['line'] for s in cluster)
        if len(lines) < 2:
            continue  # Same line, different names — probably just adjacent stations
        
        # This is a hub — multiple lines, different names
        d = dist_km(cluster[0]['geometry'], okami_chuo) if okami_chuo else 0
        mismatch_count += 1
        print(f"  HUB #{mismatch_count} ({d:.1f}km from Chuo):")
        for s in sorted(cluster, key=lambda x: x['system']):
            print(f"    {s['system']:>7s}  {s['line']:45s}  s{s['seq']:02d}  {s['name']}")

print(f"\n  Total hub mismatches: {mismatch_count}")

# ============================================================
# STEP 2: SEQUENCING CHECK — verify sequence numbers are correct
# ============================================================

print(f"\n" + "=" * 80)
print("STEP 2: SEQUENCING CHECK")
print("=" * 80)

for source_name, gdf, name_col, line_col, seq_col in [
    ('OR', or_stations, 'name_en', 'line_name', 'sequence'),
    ('Metro', metro_stations, 'name_en', 'line_id', 'station_seq'),
    ('Private', private_stations, 'name_en', 'line_name', 'sequence'),
]:
    print(f"\n  --- {source_name} ---")
    
    # Group by line
    lines = gdf[line_col].unique()
    for line in sorted(lines):
        line_stations = gdf[gdf[line_col] == line].sort_values(seq_col)
        if len(line_stations) == 0:
            continue
        
        seqs = line_stations[seq_col].tolist()
        names_list = [str(n).strip() for n in line_stations[name_col].tolist()]
        
        # Check for gaps, duplicates, or out-of-order
        issues = []
        
        # Check for duplicate sequence numbers
        seen_seqs = set()
        for i, s in enumerate(seqs):
            if s in seen_seqs:
                issues.append(f"  DUP seq {s} ({names_list[i]})")
            seen_seqs.add(s)
        
        # Check for gaps (1,2,4,5 — missing 3)
        if seqs:
            min_s = min(seqs)
            max_s = max(seqs)
            expected = set(range(min_s, max_s + 1))
            missing = expected - seen_seqs
            if missing:
                issues.append(f"  MISSING seq: {sorted(missing)}")
        
        # Check for out-of-order (sequence doesn't match geographic order)
        # Simple check: compute cumulative distance, see if it matches sequence order
        if len(line_stations) > 2:
            coords = [(r.geometry.x, r.geometry.y) for _, r in line_stations.iterrows() if r.geometry]
            if len(coords) == len(seqs):
                total_forward = 0
                total_backward = 0
                for i in range(len(coords) - 1):
                    d = math.sqrt((coords[i+1][0]-coords[i][0])**2 + (coords[i+1][1]-coords[i][1])**2)
                    total_forward += d
                # Check if reverse order has shorter total (rough check)
                # Actually just check if consecutive stations are within reasonable distance
                for i in range(len(coords) - 1):
                    d_deg = math.sqrt((coords[i+1][0]-coords[i][0])**2 + (coords[i+1][1]-coords[i][1])**2)
                    d_km = d_deg * 111
                    if d_km > 10:
                        issues.append(f"  GAP: s{seqs[i]}->s{seqs[i+1]} = {d_km:.1f}km ({names_list[i]} -> {names_list[i+1]})")
        
        if issues:
            print(f"\n  {line} ({len(line_stations)} stations, seq {min(seqs)}-{max(seqs)}):")
            for issue in issues:
                print(f"    {issue}")
        
        # Also print first/last stations for reference
        if len(line_stations) > 0:
            first = names_list[0]
            last = names_list[-1]
            print(f"  {line:50s}  {len(line_stations):>3d} stations  s{min(seqs)}->{first}  ...  s{max(seqs)}->{last}")

# ============================================================
# STEP 3: SUGGEST HUB RENAMES
# ============================================================

print(f"\n" + "=" * 80)
print("STEP 3: SUGGESTED HUB RENAMES")
print("=" * 80)

print(f"\n  For each hub mismatch, the recommended name is the one that")
print(f"  OR or Metro already uses (public systems take priority).\n")

for cluster in clusters:
    if len(cluster) < 2:
        continue
    names = set(s['name'] for s in cluster)
    lines = set(s['line'] for s in cluster)
    if len(names) <= 1 or len(lines) < 2:
        continue
    
    # Priority: OR name > Metro name > Private name
    # Also prefer the name used by the most stations
    name_counts = defaultdict(int)
    for s in cluster:
        name_counts[s['name']] += 1
    
    # Get the most common name, tie-break by system priority
    recommended = max(name_counts.items(), key=lambda x: (x[1], 
        2 if any(s['name'] == x[0] and s['system'] == 'OR' for s in cluster) else
        1 if any(s['name'] == x[0] and s['system'] == 'Metro' for s in cluster) else 0
    ))[0]
    
    d = dist_km(cluster[0]['geometry'], okami_chuo) if okami_chuo else 0
    print(f"  HUB ({d:.1f}km from Chuo) — recommended: {recommended}")
    for s in sorted(cluster, key=lambda x: x['system']):
        marker = " <-- RENAME TO " + recommended if s['name'] != recommended else ""
        print(f"    {s['system']:>7s}  {s['line']:45s}  s{s['seq']:02d}  {s['name']}{marker}")
    print()
