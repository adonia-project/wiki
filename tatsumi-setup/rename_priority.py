import geopandas as gpd
import sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

peaks_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\PEAKS NOT STALE.gpkg'
peaks = gpd.read_file(peaks_path)

lakes_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\LAKES NOT STALE.gpkg'
lakes = gpd.read_file(lakes_path)

rivers_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\RIVERS NOT STALE.gpkg'
rivers = gpd.read_file(rivers_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

def dist_to_geom_km(pt, geom):
    return pt.distance(geom) * 111.0

# Get all OR municipalities and their station positions
mun_data = defaultdict(list)
for _, row in or_stations.iterrows():
    mun = str(row.get('municipality', '')).strip()
    if mun and mun != 'Okami':
        mun_data[mun].append(row.geometry)

# For each non-hub station, find nearest municipality
print("=== PRIORITY 1: MUNICIPALITY NAMES ===\n")

# Track which names are already used
used_names = set(stations['name_en'].tolist())
# Track how many times each municipality is used
mun_use_count = defaultdict(int)

# First pass: assign municipality names
station_assignments = {}  # idx -> (new_name, kanji, reason)

for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    pt = row.geometry
    name = str(row.get('name_en', '')).strip()
    
    # Find nearest OR station and its municipality
    min_d = 999
    nearest_mun = ''
    for _, orow in or_stations.iterrows():
        d = dist_km(pt, orow.geometry)
        if d < min_d:
            min_d = d
            nearest_mun = str(orow.get('municipality', '')).strip()
    
    if min_d < 3 and nearest_mun and nearest_mun != 'Okami':
        station_assignments[idx] = {
            'mun': nearest_mun,
            'dist': min_d,
            'old_name': name,
            'pt': pt
        }

# Sort by distance (closest first) so closest stations get the base name
sorted_assignments = sorted(station_assignments.items(), key=lambda x: x[1]['dist'])

for idx, info in sorted_assignments:
    mun = info['mun']
    d = info['dist']
    old_name = info['old_name']
    line = str(stations.at[idx, 'line_name']).strip()
    seq = int(stations.at[idx, 'sequence'])
    
    # Skip if name already contains the municipality
    if mun in old_name:
        mun_use_count[mun] += 1
        continue
    
    # Determine the name pattern based on usage count
    use = mun_use_count[mun]
    
    if use == 0:
        # First use: bare municipality name
        candidate = mun
    elif use == 1:
        # Second: -shi
        candidate = f"{mun}-shi"
    elif use == 2:
        # Third: Hon-
        candidate = f"Hon-{mun}"
    else:
        # Fourth+: directional based on position relative to municipality center
        # Find centroid of OR stations in this municipality
        mun_pts = mun_data[mun]
        if mun_pts:
            avg_x = sum(p.x for p in mun_pts) / len(mun_pts)
            avg_y = sum(p.y for p in mun_pts) / len(mun_pts)
            dx = info['pt'].x - avg_x
            dy = info['pt'].y - avg_y
            if abs(dx) > abs(dy):
                direction = 'Higashi' if dx > 0 else 'Nishi'
            else:
                direction = 'Minami' if dy > 0 else 'Kita'
            candidate = f"{mun}-{direction}"
        else:
            candidate = f"{mun}-{use+1}"
    
    if candidate not in used_names:
        used_names.add(candidate)
        stations.at[idx, 'name_en'] = candidate
        mun_use_count[mun] += 1
        if use == 0:
            print(f"  {line:45s} s{seq:02d}  {old_name:25s} -> {candidate:25s}  ({mun}, {d:.1f}km)")
        else:
            print(f"  {line:45s} s{seq:02d}  {old_name:25s} -> {candidate:25s}  ({mun}, {d:.1f}km, #{use+1})")
    else:
        # Try -cho, -machi, -hara
        for suf in ['-cho', '-machi', '-hara', '-no']:
            candidate = f"{mun}{suf}"
            if candidate not in used_names:
                used_names.add(candidate)
                stations.at[idx, 'name_en'] = candidate
                mun_use_count[mun] += 1
                print(f"  {line:45s} s{seq:02d}  {old_name:25s} -> {candidate:25s}  ({mun}, {d:.1f}km, #{use+1})")
                break
        else:
            mun_use_count[mun] += 1

mun_count = sum(mun_use_count.values())
print(f"\n  Renamed {mun_count} stations to municipality names")

# === PRIORITY 2: PHYSICAL GEOGRAPHY ===
print("\n=== PRIORITY 2: PHYSICAL GEOGRAPHY ===\n")

geo_count = 0

for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    # Skip if already has a municipality name (check against mun_data)
    already_mun = False
    for mun in mun_data:
        if name == mun or name.startswith(mun) or name.startswith(f"Hon-{mun}"):
            already_mun = True
            break
    if already_mun:
        continue
    
    # Skip if already has a peak name
    already_peak = False
    for _, prow in peaks.iterrows():
        pn = str(prow.get('name', '')).strip()
        if pn in name:
            already_peak = True
            break
    if already_peak:
        continue
    
    # Check nearest lake (within 5km)
    min_lake_d = 999
    nearest_lake_name = ''
    nearest_lake_kanji = ''
    for _, lrow in lakes.iterrows():
        d = dist_to_geom_km(pt, lrow.geometry)
        if d < min_lake_d:
            min_lake_d = d
            nearest_lake_name = str(lrow.get('name', '')).strip()
            nearest_lake_kanji = str(lrow.get('kanji', '')).strip()
    
    # Check nearest river (within 2km)
    min_river_d = 999
    nearest_river_name = ''
    nearest_river_kanji = ''
    for _, rrow in rivers.iterrows():
        d = dist_to_geom_km(pt, rrow.geometry)
        if d < min_river_d:
            min_river_d = d
            nearest_river_name = str(rrow.get('name', '')).strip()
            nearest_river_kanji = str(rrow.get('kanji', '')).strip()
    
    # Check nearest peak (within 8km)
    min_peak_d = 999
    nearest_peak_name = ''
    nearest_peak_kanji = ''
    for _, prow in peaks.iterrows():
        d = dist_km(pt, prow.geometry)
        if d < min_peak_d:
            min_peak_d = d
            nearest_peak_name = str(prow.get('name', '')).strip()
            nearest_peak_kanji = str(prow.get('kanji', '')).strip()
    
    # Apply: lake first (closest), then river, then peak
    new_name = None
    new_kanji = None
    reason = ''
    
    if min_lake_d < 5 and nearest_lake_name and nearest_lake_name not in name:
        for suf in ['-ko', '-guchi', '-hara', '-cho']:
            candidate = nearest_lake_name + suf
            if candidate not in used_names:
                new_name = candidate
                new_kanji = nearest_lake_kanji + {'-ko': '湖', '-guchi': '口', '-hara': '原', '-cho': '町'}[suf]
                reason = f"lake {nearest_lake_name} ({min_lake_d:.1f}km)"
                break
    
    if not new_name and min_river_d < 2 and nearest_river_name and nearest_river_name not in name:
        for suf in ['-gawa', '-bashi', '-kuchi', '-hara']:
            candidate = nearest_river_name + suf
            if candidate not in used_names:
                new_name = candidate
                new_kanji = nearest_river_kanji + {'-gawa': '川', '-bashi': '橋', '-kuchi': '口', '-hara': '原'}[suf]
                reason = f"river {nearest_river_name} ({min_river_d:.1f}km)"
                break
    
    if not new_name and min_peak_d < 8 and nearest_peak_name and nearest_peak_name not in name:
        for suf in ['', '-cho', '-machi']:
            candidate = nearest_peak_name + suf
            if candidate not in used_names:
                new_name = candidate
                new_kanji = nearest_peak_kanji if suf == '' else nearest_peak_kanji + {'-cho': '町', '-machi': '町'}[suf]
                reason = f"peak {nearest_peak_name} ({min_peak_d:.1f}km)"
                break
    
    if new_name:
        used_names.add(new_name)
        stations.at[idx, 'name_en'] = new_name
        if new_kanji:
            stations.at[idx, 'name_jp'] = new_kanji
        geo_count += 1
        print(f"  {line:45s} s{seq:02d}  {name:25s} -> {new_name:25s}  ({reason})")

print(f"\n  Renamed {geo_count} stations to geographic names")

# === PRIORITY 3: SIMPLIFY REMAINING SUFFIXES ===
print("\n=== PRIORITY 3: SIMPLIFY REMAINING ===\n")

strip_suffixes = [
    '-cho', '-machi', '-hara', '-no', '-sawa', '-ki', '-ba', '-tsu',
    '-kuchi', '-zato', '-go', '-mura', '-saki', '-yama', '-mori',
    '-oka', '-bashi', '-gawa', '-tani', '-ura', '-minato',
    '-shita', '-ue', '-naka', '-da',
]

stripped = 0
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    
    # Skip meaningful patterns
    if name.startswith('Hon-'):
        continue
    if re.match(r'^.+-(Kita|Minami|Higashi|Nishi)$', name):
        continue
    if name.endswith('-shi') or name.endswith('-ko'):
        continue
    if name.endswith('dake') or name.endswith('yama'):
        continue
    
    for suf in strip_suffixes:
        if name.endswith(suf) and len(name) > len(suf) + 3:
            base = name[:-len(suf)]
            if base not in used_names and len(base) >= 3:
                stations.at[idx, 'name_en'] = base
                used_names.add(base)
                stripped += 1
                break

print(f"  Stripped suffixes from {stripped} stations")

# === FINAL CHECK ===
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
print(f"\n  Duplicates: {len(dups)}")
for n, c in dups.items():
    rows = stations[stations['name_en'] == n]
    pts = [(r, r.geometry) for _, r in rows.iterrows()]
    if len(pts) >= 2:
        d = dist_km(pts[0][1], pts[1][1])
        print(f"    {n} ({c}x, {d:.2f}km apart)")

stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\n  Saved to {stations_path}")
