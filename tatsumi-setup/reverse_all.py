import geopandas as gpd
import pandas as pd
import sys, math, re
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

# Read the full log
log_path = r'C:\Users\Carl\.letta\projects\B__02_GIT_CONNECTED_wiki\agent-tools\read-33a4c008-8c7f-4eed-8da2-35340c557bd3.txt'
with open(log_path, 'r', encoding='utf-8') as f:
    log = f.read()

# Find Okami Chuo for distance
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
chuo = None
for _, r in or_s.iterrows():
    if str(r.get('name_en','')).strip() == 'Okami Chuo':
        chuo = r.geometry; break

def dk(p1, p2):
    dx=(p1.x-p2.x)*106.5; dy=(p1.y-p2.y)*111.0
    return math.sqrt(dx*dx+dy*dy)

# ============================================================
# Parse STEP 1 to get original hub cluster data
# Format per hub:
#   HUB #N (Xkm from Chuo):
#       Metro  sSEQ  NAME      (or "Metro  sSEQ  NAME")
#       OR  LINE  sSEQ  NAME
#       Private  LINE  sSEQ  NAME
# ============================================================

step1 = log[log.find('STEP 1'):log.find('STEP 2')]
current_hub = None
current_hub_dist = 0
hub_stations = []  # list of (hub_num, hub_dist, system, line, seq, original_name)

for line in step1.split('\n'):
    line = line.strip()
    m = re.search(r'HUB #(\d+) \(([\d.]+)km', line)
    if m:
        current_hub = int(m.group(1))
        current_hub_dist = float(m.group(2))
        continue
    
    # Parse station lines
    # Metro: "Metro  s20  Okami Chuo" or "Metro  s00  Okami Chuo"
    # OR: "OR  OR Main Line  s01  Okami Chuo"
    # Private: "Private  LINE  sSEQ  NAME"
    
    if 'Metro' in line and 's' in line:
        m = re.search(r'Metro\s+(s\d+)\s+(.+)', line)
        if m:
            seq = int(m.group(1)[1:])
            name = m.group(2).strip()
            hub_stations.append({
                'hub': current_hub, 'hub_dist': current_hub_dist,
                'system': 'Metro', 'line': '', 'seq': seq, 'name': name
            })
    elif line.startswith('OR ') or ' OR ' in line:
        m = re.search(r'OR\s+(.+?)\s+(s\d+)\s+(.+)', line)
        if m:
            line_name = m.group(1).strip()
            seq = int(m.group(2)[1:])
            name = m.group(3).strip()
            hub_stations.append({
                'hub': current_hub, 'hub_dist': current_hub_dist,
                'system': 'OR', 'line': line_name, 'seq': seq, 'name': name
            })
    elif 'Private' in line:
        m = re.search(r'Private\s+(.+?)\s+(s\d+)\s+(.+)', line)
        if m:
            line_name = m.group(1).strip()
            seq = int(m.group(2)[1:])
            name = m.group(3).strip()
            hub_stations.append({
                'hub': current_hub, 'hub_dist': current_hub_dist,
                'system': 'Private', 'line': line_name, 'seq': seq, 'name': name
            })

print(f"  Parsed {len(hub_stations)} station entries from STEP 1 log")

# ============================================================
# Parse STEP 2 to get rename decisions
# ============================================================

step2 = log[log.find('STEP 2'):log.find('STEP 3')]
current_best = None
current_dist = None
renames = []  # (hub_dist, best_name, original_name, system, line)

for line in step2.split('\n'):
    line = line.strip()
    m = re.search(r"HUB at ([\d.]+)km.*best name: '([^']+)'", line)
    if m:
        current_dist = float(m.group(1))
        current_best = m.group(2)
        continue
    
    if '-> RENAME' in line:
        before = line[:line.find('-> RENAME')].strip()
        sys = ''
        if 'Metro' in before: sys = 'Metro'
        elif 'Private' in before: sys = 'Private'
        elif ' OR ' in before: sys = 'OR'
        
        tokens = [t.strip() for t in before.split('  ') if t.strip()]
        original_name = ''
        line_name = ''
        
        if sys in ('OR', 'Private') and len(tokens) >= 3:
            line_name = tokens[1]
            original_name = ' '.join(tokens[2:])
        elif sys == 'Metro' and len(tokens) >= 2:
            original_name = ' '.join(tokens[1:])
        
        if original_name and current_best:
            renames.append({
                'dist': current_dist, 'best_name': current_best,
                'original_name': original_name, 'system': sys, 'line': line_name
            })

print(f"  Parsed {len(renames)} renames from STEP 2 log")

# ============================================================
# For Metro stations: match by (hub_dist, seq) to find original names
# The STEP 1 log shows (hub_dist, seq, original_name) for each station
# The current GeoPackage has (seq, current_name, line_code, distance)
# Match by (seq, distance_to_chuo) to find which station was renamed
# ============================================================

# Build a lookup: for each (hub_dist, seq, system) -> original_name
# from the STEP 1 data
step1_lookup = {}
for hs in hub_stations:
    if hs['system'] == 'Metro':
        key = (round(hs['hub_dist'], 1), hs['seq'])
        step1_lookup[key] = hs['name']

# For each rename, find the matching STEP 1 entry to get the line_code
# We know: (hub_dist, original_name, system) from the rename
# And: (hub_dist, seq, original_name, system) from STEP 1
# So we can find the seq by matching (hub_dist, original_name) in STEP 1

# Build: (hub_dist, original_name) -> seq for Metro
name_to_seq = {}
for hs in hub_stations:
    if hs['system'] == 'Metro':
        key = (round(hs['hub_dist'], 1), hs['name'])
        if key not in name_to_seq:
            name_to_seq[key] = []
        name_to_seq[key].append(hs['seq'])

# Now, for each Metro rename, find the seq and then find the station in the current GeoPackage
metro_fixes = []
for rn in renames:
    if rn['system'] != 'Metro':
        continue
    hub_dist = rn['dist']
    orig = rn['original_name']
    best = rn['best_name']
    
    # Find seq from STEP 1
    key = (round(hub_dist, 1), orig)
    seqs = name_to_seq.get(key, [])
    
    if not seqs:
        # Try with slightly different distance
        for d_offset in [-0.1, 0.1, -0.2, 0.2]:
            key2 = (round(hub_dist + d_offset, 1), orig)
            if key2 in name_to_seq:
                seqs = name_to_seq[key2]
                break
    
    if not seqs:
        print(f"  *** No seq found for: {orig} -> {best} at {hub_dist}km")
        continue
    
    for seq in seqs:
        # Find station in current GeoPackage with this seq and name == best
        # The current name might be "best" or "best (X)" with a suffix
        # Or it might already be restored to orig
        candidates = metro[metro['sequence'] == seq]
        for idx, row in candidates.iterrows():
            current_name = str(row.get('name_en', '')).strip()
            base_name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', current_name)
            if base_name == best:
                # This station was renamed! Restore it.
                line_code = str(row.get('line_code', '')).strip()
                # Add back the line code suffix
                if line_code and not current_name.endswith(f'({line_code})'):
                    new_name = f"{orig} ({line_code})"
                else:
                    new_name = orig
                metro.at[idx, 'name_en'] = new_name
                print(f"  FIXED: seq={seq} '{current_name}' -> '{new_name}'  (line={line_code})")
                metro_fixes.append(idx)
                break

# ============================================================
# For Private stations: match by (line, distance)
# ============================================================
priv_fixes = []
for rn in renames:
    if rn['system'] != 'Private':
        continue
    hub_dist = rn['dist']
    orig = rn['original_name']
    best = rn['best_name']
    line_name = rn['line']
    
    # Find in current GeoPackage
    for idx, row in priv.iterrows():
        current_name = str(row.get('name_en', '')).strip()
        current_line = str(row.get('line_name', '')).strip()
        d = dk(row.geometry, chuo) if chuo else 0
        if current_name == best and (not line_name or current_line == line_name):
            if abs(d - hub_dist) < 1.5:
                priv.at[idx, 'name_en'] = orig
                print(f"  FIXED: '{current_name}' -> '{orig}'  (line={current_line}, {d:.1f}km)")
                priv_fixes.append(idx)
                break

# ============================================================
# Check for any remaining stations without suffix that might be renamed
# ============================================================
print(f"\n=== CHECKING FOR REMAINING RENAMED METRO STATIONS ===")
no_suffix = []
for idx, row in metro.iterrows():
    name = str(row.get('name_en', '')).strip()
    if not re.search(r'\([A-Z]{1,2}\)$', name) and name and name != 'None':
        # This station has no line code suffix — might be renamed
        d = dk(row.geometry, chuo) if chuo else 0
        # Check if this name appears in the STEP 1 log as a "best name" (renamed TO)
        is_best = any(rn['best_name'] == name for rn in renames if rn['system'] == 'Metro')
        if is_best:
            no_suffix.append((idx, name, row.get('line_code',''), row.get('sequence',''), d))

if no_suffix:
    print(f"  Found {len(no_suffix)} stations without suffix that match a best name:")
    for idx, name, lc, seq, d in no_suffix:
        print(f"    idx={idx} name='{name}' line={lc} seq={seq} d={d:.1f}km")
else:
    print(f"  None found — all reversed!")

# Save
metro.to_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
priv.to_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations', driver='GPKG')
print(f"\n  Metro fixed: {len(metro_fixes)}")
print(f"  Private fixed: {len(priv_fixes)}")
print(f"  Saved")
