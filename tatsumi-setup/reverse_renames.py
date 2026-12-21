import geopandas as gpd
import pandas as pd
import sys, math, re
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_s = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations')
metro_s = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
priv_s = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

# Read the full log file to parse the renames
log_path = r'C:\Users\Carl\.letta\projects\B__02_GIT_CONNECTED_wiki\agent-tools\read-33a4c008-8c7f-4eed-8da2-35340c557bd3.txt'
with open(log_path, 'r', encoding='utf-8') as f:
    log = f.read()

# Parse STEP 1 to get original station info per hub
# Format: "HUB #N (Xkm from Chuo):" then lines like:
# "      Metro  s20  Okami Chuo" or "         OR  OR Main Line  s01  Okami Chuo"

# Also parse STEP 2 for the rename decisions
# Format: "  HUB at Xkm from Chuo — best name: 'NAME'" then lines with "(keep)" or "RENAME"

# Build a mapping: for each hub, what was renamed
# Step 1: extract hub clusters with original names
step1_section = log[log.find('STEP 1'):log.find('STEP 2')]
step2_section = log[log.find('STEP 2'):log.find('STEP 3')]

# Parse Step 2 to get (best_name, hub_distance) for each hub
# and which stations were RENAMED (original_name, system, line)
import re as re2

hubs_renamed = []  # list of (hub_dist, best_name, original_name, system, line)

# Parse step 2
current_best = None
current_dist = None
for line in step2_section.split('\n'):
    line = line.strip()
    # Match: "HUB at Xkm from Chuo — best name: 'NAME'"
    m = re2.search(r"HUB at ([\d.]+)km from Chuo.*best name: '([^']+)'", line)
    if m:
        current_dist = float(m.group(1))
        current_best = m.group(2)
        continue
    
    # Match: "RENAME" lines
    # Format: "  Metro  LINE  ORIGINAL_NAME  -> RENAME" or "  Metro  ORIGINAL_NAME  -> RENAME"
    if '-> RENAME' in line:
        # Extract system
        parts = line.split()
        sys = ''
        original_name = ''
        line_name = ''
        
        if 'Metro' in line:
            sys = 'Metro'
        elif 'OR' in line and 'Private' not in line:
            sys = 'OR'
        elif 'Private' in line:
            sys = 'Private'
        
        # Find the original name (between system/line and "-> RENAME")
        rename_idx = line.find('-> RENAME')
        before = line[:rename_idx].strip()
        
        # For OR/Private: "OR  OR Main Line  Original Name"
        # For Metro: "Metro  Original Name"
        if sys == 'OR' or sys == 'Private':
            # Skip system name, then line name, then original name
            tokens = before.split('  ')
            # Filter out empty
            tokens = [t.strip() for t in tokens if t.strip()]
            # tokens[0] = system, tokens[1] = line, tokens[2:] = original name
            if len(tokens) >= 3:
                line_name = tokens[1]
                original_name = ' '.join(tokens[2:])
            elif len(tokens) >= 2:
                original_name = tokens[1]
        elif sys == 'Metro':
            tokens = before.split('  ')
            tokens = [t.strip() for t in tokens if t.strip()]
            if len(tokens) >= 2:
                original_name = ' '.join(tokens[1:])
        
        if original_name and current_best:
            hubs_renamed.append({
                'dist': current_dist,
                'best_name': current_best,
                'original_name': original_name,
                'system': sys,
                'line': line_name
            })

print(f"  Parsed {len(hubs_renamed)} renames from log")

# Now reverse: for each rename, find the station in the current GeoPackage
# that has name == best_name, on the specified system, and near the hub distance
# Change it back to original_name

def dk(p1, p2):
    dx = (p1.x-p2.x)*106.5; dy = (p1.y-p2.y)*111.0
    return math.sqrt(dx*dx+dy*dy)

# Find Okami Chuo for distance reference
okami_chuo = None
for _, row in or_s.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

# Build station lists with distance from Chuo
metro_stations = []
for idx, row in metro_s.iterrows():
    d = dk(row.geometry, okami_chuo) if okami_chuo else 0
    metro_stations.append({'idx': idx, 'name': str(row.get('name_en','')).strip(), 'line': str(row.get('line_code','')).strip(), 'dist': d, 'gdf': metro_s})

priv_stations = []
for idx, row in priv_s.iterrows():
    d = dk(row.geometry, okami_chuo) if okami_chuo else 0
    priv_stations.append({'idx': idx, 'name': str(row.get('name_en','')).strip(), 'line': str(row.get('line_name','')).strip(), 'dist': d, 'gdf': priv_s})

or_stations = []
for idx, row in or_s.iterrows():
    d = dk(row.geometry, okami_chuo) if okami_chuo else 0
    or_stations.append({'idx': idx, 'name': str(row.get('name_en','')).strip(), 'line': str(row.get('line_name','')).strip(), 'dist': d, 'gdf': or_s})

# Apply reversals
reversed_count = 0
used = set()  # track (system, idx) pairs already used

for rn in hubs_renamed:
    best = rn['best_name']
    orig = rn['original_name']
    sys = rn['system']
    line = rn['line']
    hub_dist = rn['dist']
    
    # Find matching station
    candidates = []
    if sys == 'Metro':
        for s in metro_stations:
            if s['name'] == best and (s['idx'], 'Metro') not in used:
                # Match by distance to hub (within 1km of hub distance)
                if abs(s['dist'] - hub_dist) < 1.5:
                    candidates.append(s)
    elif sys == 'Private':
        for s in priv_stations:
            if s['name'] == best and (s['idx'], 'Private') not in used:
                if line and s['line'] == line:
                    candidates.append(s)
                elif not line:
                    if abs(s['dist'] - hub_dist) < 1.5:
                        candidates.append(s)
    elif sys == 'OR':
        for s in or_stations:
            if s['name'] == best and (s['idx'], 'OR') not in used:
                if line and s['line'] == line:
                    candidates.append(s)
    
    # Pick the closest candidate
    if candidates:
        # Sort by distance to hub
        candidates.sort(key=lambda x: abs(x['dist'] - hub_dist))
        chosen = candidates[0]
        used.add((chosen['idx'], sys))
        
        # Rename back
        if sys == 'Metro':
            metro_s.at[chosen['idx'], 'name_en'] = orig
        elif sys == 'Private':
            priv_s.at[chosen['idx'], 'name_en'] = orig
        elif sys == 'OR':
            or_s.at[chosen['idx'], 'name_en'] = orig
        
        print(f"  Reversed: {best} -> {orig}  ({sys}, {line}, {chosen['dist']:.1f}km)")
        reversed_count += 1
    else:
        print(f"  *** NOT FOUND: {best} -> {orig}  ({sys}, {line}, {hub_dist:.1f}km)")

print(f"\n  Reversed {reversed_count} of {len(hubs_renamed)} renames")

# Save
or_s.to_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations', driver='GPKG')
metro_s.to_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
priv_s.to_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations', driver='GPKG')
print(f"  All saved")
