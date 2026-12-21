import geopandas as gpd
import sys, math, re
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Get municipality centroids
from collections import defaultdict
mun_pts = defaultdict(list)
for _, row in or_stations.iterrows():
    mun = str(row.get('municipality', '')).strip()
    if mun and mun != 'Okami':
        mun_pts[mun].append(row.geometry)

# Carl's specific changes — don't touch these
carl_names = {'Ame-ko', 'Shimohoo-ko', 'Yuki-ko', 'Shimokuri-ko', 'Fukuroi',
             'Kasumi-ko', 'Fujisato', 'Minami-Akita', 'Takasugi', 'Nishi-Yokote',
             'Yokote-shi', 'Tarekubo', 'Tabata'}

used_names = set(stations['name_en'].tolist())
applied = 0

print("=== RENAMING STATIONS TO MUNICIPALITY NAMES ===\n")

for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    # Skip Carl's specific changes
    if name in carl_names:
        continue
    
    # Skip peak names
    if 'dake' in name:
        continue
    
    # Skip -ko (lake names, Carl's changes)
    if name.endswith('-ko'):
        continue
    
    # Find nearest municipality
    min_d = 999
    nearest_mun = ''
    for mun, pts in mun_pts.items():
        avg_x = sum(p.x for p in pts) / len(pts)
        avg_y = sum(p.y for p in pts) / len(pts)
        d = dist_km(pt, type(pts[0])(avg_x, avg_y))
        if d < min_d:
            min_d = d
            nearest_mun = mun
    
    # Skip if already has municipality name
    if nearest_mun.lower() in name.lower() or nearest_mun.replace('-', '').lower() in name.lower().replace('-', ''):
        continue
    
    # Skip if too far (> 5km)
    if min_d > 5:
        continue
    
    # Skip Hon- prefix (already municipality-based)
    if name.startswith('Hon-'):
        continue
    
    # Skip directional suffix on municipality (already municipality-based)
    if re.match(r'^.+-(Kita|Minami|Higashi|Nishi)$', name):
        # Check if the base is a municipality
        base = re.match(r'^(.+)-(Kita|Minami|Higashi|Nishi)$', name).group(1)
        if base in mun_pts:
            continue
    
    # Generate new name using -shi, Hon-, or bare name
    candidates = []
    
    # Try bare name first (simplest)
    if nearest_mun not in used_names:
        candidates.append(nearest_mun)
    
    # Try -shi
    shi_name = f"{nearest_mun}-shi"
    if shi_name not in used_names:
        candidates.append(shi_name)
    
    # Try Hon-
    hon_name = f"Hon-{nearest_mun}"
    if hon_name not in used_names:
        candidates.append(hon_name)
    
    # Try directional suffixes
    for d in ['-Kita', '-Minami', '-Higashi', '-Nishi']:
        d_name = f"{nearest_mun}{d}"
        if d_name not in used_names:
            candidates.append(d_name)
    
    # Try simple suffixes
    for s in ['-cho', '-hara', '-no']:
        s_name = f"{nearest_mun}{s}"
        if s_name not in used_names:
            candidates.append(s_name)
    
    if candidates:
        new_name = candidates[0]
        used_names.add(new_name)
        stations.at[idx, 'name_en'] = new_name
        applied += 1
        print(f"  {line:45s} s{seq:02d}  {name:25s} -> {new_name:25s}  ({nearest_mun}, {min_d:.1f}km)")

print(f"\n  Renamed {applied} stations")

# Check for duplicates
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
print(f"  Duplicates: {len(dups)}")
for n, c in dups.items():
    rows = stations[stations['name_en'] == n]
    pts = [(r, r.geometry) for _, r in rows.iterrows()]
    if len(pts) >= 2:
        d = dist_km(pts[0][1], pts[1][1])
        print(f"    {n} ({c}x, {d:.2f}km apart)")

stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\n  Saved to {stations_path}")
