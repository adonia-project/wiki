import geopandas as gpd
from shapely.geometry import Point
from collections import defaultdict
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Read v4
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v4.gpkg'
stations = gpd.read_file(stations_path, layer='OR Stations')

okami_chuo = Point(158.2398, -16.7422)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

# Find the remaining close pairs
print("=== FINDING REMAINING CLOSE PAIRS ===\n")

line_groups = defaultdict(list)
for idx, row in stations.iterrows():
    line_groups[str(row.get('line_name', '')).strip()].append((idx, row))

remove_indices = []

for line_name, stns in line_groups.items():
    stns_sorted = sorted(stns, key=lambda x: int(x[1].get('sequence', 0)))
    
    # Special case: Loop line — first and last station at same point is OK
    is_loop = 'Loop' in line_name
    
    i = 0
    while i < len(stns_sorted) - 1:
        idx1, s1 = stns_sorted[i]
        idx2, s2 = stns_sorted[i + 1]
        d = dist_km(s1.geometry, s2.geometry)
        
        if d < 1.2:
            # Skip if this is the loop line's first/last pair at same point
            if is_loop and i == 0 and d < 0.1:
                last_idx, last_s = stns_sorted[-1]
                if dist_km(s1.geometry, last_s.geometry) < 0.1:
                    print(f"  {line_name}: Loop start/end at same point -- OK (expected)")
                    i += 1
                    continue
            
            # Determine which to remove
            is_hub1 = bool(s1.get('is_hub', False))
            is_hub2 = bool(s2.get('is_hub', False))
            d1 = dist_km(s1.geometry, okami_chuo)
            d2 = dist_km(s2.geometry, okami_chuo)
            
            if is_hub1 and not is_hub2:
                remove_idx = idx2
                keep = f"s{int(s1['sequence']):02d} (hub)"
                stns_sorted.pop(i + 1)
            elif is_hub2 and not is_hub1:
                remove_idx = idx1
                keep = f"s{int(s2['sequence']):02d} (hub)"
                stns_sorted.pop(i)
            elif d1 <= d2:
                remove_idx = idx2
                keep = f"s{int(s1['sequence']):02d} (closer to chuo)"
                stns_sorted.pop(i + 1)
            else:
                remove_idx = idx1
                keep = f"s{int(s2['sequence']):02d} (closer to chuo)"
                stns_sorted.pop(i)
            
            remove_indices.append(remove_idx)
            print(f"  {line_name:40s}  d={d:.2f}km  remove s{int(s1['sequence']):02d}/s{int(s2['sequence']):02d}  keep {keep}")
        else:
            i += 1

# Also check: same line, same exact point (0.00km) — these are duplicates
for line_name, stns in line_groups.items():
    if 'Loop' in line_name:
        continue  # loop start/end is expected
    stns_sorted = sorted(stns, key=lambda x: int(x[1].get('sequence', 0)))
    for i in range(len(stns_sorted) - 1):
        idx1, s1 = stns_sorted[i]
        idx2, s2 = stns_sorted[i + 1]
        d = dist_km(s1.geometry, s2.geometry)
        if d < 0.01 and idx1 not in remove_indices and idx2 not in remove_indices:
            # Exact duplicate on same line — remove the second one
            is_hub1 = bool(s1.get('is_hub', False))
            is_hub2 = bool(s2.get('is_hub', False))
            if is_hub2 and not is_hub1:
                remove_indices.append(idx1)
                print(f"  {line_name:40s}  EXACT DUP  remove s{int(s1['sequence']):02d}  keep s{int(s2['sequence']):02d} (hub)")
            else:
                remove_indices.append(idx2)
                print(f"  {line_name:40s}  EXACT DUP  remove s{int(s2['sequence']):02d}  keep s{int(s1['sequence']):02d} (hub/closer)")

print(f"\n  Total to remove: {len(remove_indices)}")

# Remove
stations = stations.drop(index=remove_indices).reset_index(drop=True)

# Renumber
print("\n=== RENUMBERING ===")
for line_name in sorted(stations['line_name'].unique()):
    mask = stations['line_name'] == line_name
    line_stations = stations[mask].sort_values('dist_from_chuo_km')
    new_seq = 1
    for idx in line_stations.index:
        stations.at[idx, 'sequence'] = new_seq
        new_seq += 1
    print(f"  {line_name:40s}  {new_seq - 1} stations")

# Final spacing check
print("\n=== FINAL SPACING CHECK ===")
all_ok = True
for line_name in sorted(stations['line_name'].unique()):
    stns = stations[stations['line_name'] == line_name].sort_values('sequence')
    is_loop = 'Loop' in line_name
    prev_pt = None
    prev_seq = None
    for _, row in stns.iterrows():
        if prev_pt:
            d = dist_km(prev_pt, row.geometry)
            if d < 1.2:
                # OK if it's the loop's first/last
                if is_loop and dist_km(prev_pt, okami_chuo) < 0.1 and dist_km(row.geometry, okami_chuo) < 0.1:
                    continue
                print(f"  {line_name:40s}  s{int(prev_seq):02d}->s{int(row['sequence']):02d}  d={d:.2f}km  *** STILL CLOSE")
                all_ok = False
        prev_pt = row.geometry
        prev_seq = int(row['sequence'])

if all_ok:
    print("  All spacing OK!")

# Save
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v4.gpkg'
import os
if os.path.exists(output_path):
    try:
        os.remove(output_path)
    except:
        output_path = output_path.replace('v4', 'v4b')

stations.to_file(output_path, layer='OR Stations', driver='GPKG')
print(f"\nSaved to: {output_path}")
print(f"  {len(stations)} stations")
print(f"  {len(stations[stations['is_hub'] == True])} hubs")
