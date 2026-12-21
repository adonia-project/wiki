import geopandas as gpd
import pandas as pd
import sys
from shapely.geometry import Point
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

# Original station IDs — never rename
original_prefixes = {'M', 'Z', 'T', 'A', 'B', 'K'}
original_special = {'C01', 'S01', 'S02', 'S03', 'S04', 'I01', 'I02', 'I03', 'I04', 'R01'}

def is_original(sid):
    s = str(sid).strip()
    if s in original_special:
        return True
    if len(s) >= 3 and s[0] in original_prefixes and s[1:3].isdigit():
        return True
    return False

# Step 1: Find all line intersections
print("=== FINDING ALL LINE INTERSECTIONS ===")
intersections = []
for i, l1 in lines.iterrows():
    for j, l2 in lines.iterrows():
        if i >= j:
            continue
        lc1 = str(l1['letter code']).strip()
        lc2 = str(l2['letter code']).strip()
        
        crossing = l1.geometry.intersection(l2.geometry)
        if crossing.is_empty:
            dist = l1.geometry.distance(l2.geometry)
            if dist < 0.003 and dist > 0:
                p1, p2 = nearest_points(l1.geometry, l2.geometry)
                mid = Point((p1.x + p2.x)/2, (p1.y + p2.y)/2)
                intersections.append((lc1, lc2, mid))
            continue
        
        if crossing.geom_type == 'Point':
            intersections.append((lc1, lc2, crossing))
        elif crossing.geom_type == 'MultiPoint':
            for pt in crossing.geoms:
                intersections.append((lc1, lc2, pt))
        elif crossing.geom_type == 'GeometryCollection':
            for geom in crossing.geoms:
                if geom.geom_type == 'Point':
                    intersections.append((lc1, lc2, geom))

print(f"Found {len(intersections)} intersection points")

# Step 2: For each intersection, find stations on both lines within 300m
# and make sure they have the SAME name
print("\n=== FIXING HUB STATION NAMES ===")
hub_threshold = 0.003  # 300m

fixes = 0
for lc1, lc2, pt in intersections:
    # Find stations near this point on both lines
    st1 = []  # stations on line 1
    st2 = []  # stations on line 2
    for idx, row in stations.iterrows():
        lc = str(row.get('line_code', '')).strip()
        if lc not in (lc1, lc2):
            continue
        d = row.geometry.distance(pt)
        if d < hub_threshold:
            if lc == lc1:
                st1.append((idx, row, d))
            else:
                st2.append((idx, row, d))
    
    if len(st1) == 0 or len(st2) == 0:
        continue  # no station on one of the lines
    
    # Sort by distance
    st1.sort(key=lambda x: x[2])
    st2.sort(key=lambda x: x[2])
    
    # Get the closest station on each line
    idx1, row1, d1 = st1[0]
    idx2, row2, d2 = st2[0]
    
    name1 = str(row1.get('name_en', '')).strip()
    name2 = str(row2.get('name_en', '')).strip()
    sid1 = str(row1.get('station_id', '')).strip()
    sid2 = str(row2.get('station_id', '')).strip()
    
    if name1 == name2:
        continue  # already same name
    
    # Determine which name to use:
    # Priority: original station > any station
    orig1 = is_original(sid1)
    orig2 = is_original(sid2)
    
    if orig1 and not orig2:
        # Use name1, rename station 2
        stations.at[idx2, 'name_en'] = name1
        stations.at[idx2, 'name_jp'] = str(row1.get('name_jp', ''))
        fixes += 1
        print(f"  {lc1}x{lc2}: {name2} -> {name1} (orig on {lc1})")
    elif orig2 and not orig1:
        # Use name2, rename station 1
        stations.at[idx1, 'name_en'] = name2
        stations.at[idx1, 'name_jp'] = str(row2.get('name_jp', ''))
        fixes += 1
        print(f"  {lc1}x{lc2}: {name1} -> {name2} (orig on {lc2})")
    elif orig1 and orig2:
        # Both original — keep both names (they're different stations with different names)
        # This is like Shibuya station on multiple lines — same location, different names
        # Actually no, Carl wants them to have the same name
        # Use the one on the "primary" line (lower letter code)
        if lc1 < lc2:
            stations.at[idx2, 'name_en'] = name1
            stations.at[idx2, 'name_jp'] = str(row1.get('name_jp', ''))
            fixes += 1
            print(f"  {lc1}x{lc2}: {name2} -> {name1} (both orig, {lc1} priority)")
        else:
            stations.at[idx1, 'name_en'] = name2
            stations.at[idx1, 'name_jp'] = str(row2.get('name_jp', ''))
            fixes += 1
            print(f"  {lc1}x{lc2}: {name1} -> {name2} (both orig, {lc2} priority)")
    else:
        # Neither original — use the more creative/interesting name
        # Prefer the one that's not a single-word generic name
        # Actually, just pick the one that sounds better — use the first alphabetically
        if name1 < name2:
            stations.at[idx2, 'name_en'] = name1
            stations.at[idx2, 'name_jp'] = str(row1.get('name_jp', ''))
            fixes += 1
            print(f"  {lc1}x{lc2}: {name2} -> {name1}")
        else:
            stations.at[idx1, 'name_en'] = name2
            stations.at[idx1, 'name_jp'] = str(row2.get('name_jp', ''))
            fixes += 1
            print(f"  {lc1}x{lc2}: {name1} -> {name2}")

print(f"\nFixed {fixes} hub station name mismatches")

# Fix sequences
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

# Print hub summary
print("\n=== HUB STATIONS (multi-line) ===")
name_lines = {}
for _, row in stations.iterrows():
    name = str(row.get('name_en', ''))
    lc = str(row.get('line_code', '')).strip()
    if name not in name_lines:
        name_lines[name] = set()
    name_lines[name].add(lc)

hub_count = 0
for name, lcs in sorted(name_lines.items()):
    if len(lcs) >= 2:
        print(f"  {name}: {', '.join(sorted(lcs))}")
        hub_count += 1
print(f"Total hubs: {hub_count}")

# Check for duplicates on same line
print("\n=== DUPLICATES ON SAME LINE ===")
found = False
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        found = True
        for _, row in dups.sort_values('name_en').iterrows():
            print(f"  {lc}: {row['name_en']} ({row['station_id']})")
if not found:
    print("  None!")

print(f"\nTotal stations: {len(stations)}")
stations.to_file(path, driver='GPKG')
print("Saved")
