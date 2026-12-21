import geopandas as gpd
from shapely.geometry import Point
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

# Read current stations
path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Read Shinkansen stations
shinkansen_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Harujima Shinkansen Stations Snapped.gpkg'
shinkansen = gpd.read_file(shinkansen_path)

# Read municipal data for "real" town positions
import os
muni_base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE'
import pandas as pd
muni_frames = []
for f in os.listdir(muni_base):
    if f.startswith('OKMUN_') and f.endswith('.gpkg'):
        muni_frames.append(gpd.read_file(os.path.join(muni_base, f)))
municipalities = gpd.GeoDataFrame(pd.concat(muni_frames, ignore_index=True), crs=muni_frames[0].crs)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

# Build lookup: town name -> centroid position (from municipal boundary)
town_centroids = {}
for _, row in municipalities.iterrows():
    name = str(row.get('Name', '')).strip()
    geom = row.geometry
    if geom and name:
        centroid = geom.centroid
        if name not in town_centroids:
            town_centroids[name] = centroid

# Build lookup: Shinkansen station name -> position
shinkansen_pos = {}
for _, row in shinkansen.iterrows():
    name = str(row.get('Name', '')).strip()
    if name and row.geometry:
        shinkansen_pos[name] = row.geometry

# Find all stations with directional prefixes
# Match: BASE-Dir (e.g., Akita-Kita) or Dir-BASE (e.g., Kita-Akita)
directional_stations = []
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    pt = row.geometry
    
    # Match Dir-BASE pattern (Kita-Akita, Minami-Okazaki, etc.)
    match1 = re.match(r'^(Higashi|Nishi|Minami|Kita)-(.+)', name)
    # Match BASE-Dir pattern (Akita-Kita, Okazaki-Minami, etc.)
    match2 = re.match(r'^(.+)-(Higashi|Nishi|Minami|Kita)$', name)
    
    if match1:
        direction = match1.group(1)
        base_name = match1.group(2)
        pattern = 'Dir-BASE'
    elif match2:
        base_name = match2.group(1)
        direction = match2.group(2)
        pattern = 'BASE-Dir'
    else:
        continue
    
    # Find the base station (the one named exactly base_name)
    base_positions = []
    for _, srow in stations.iterrows():
        sn = str(srow.get('name_en', '')).strip()
        if sn == base_name:
            base_positions.append(srow.geometry)
    
    directional_stations.append({
        'idx': idx,
        'line': line,
        'seq': seq,
        'name': name,
        'direction': direction,
        'base_name': base_name,
        'pattern': pattern,
        'pt': pt,
        'base_positions': base_positions,
    })

print(f"=== FULL DIRECTIONAL AUDIT ===")
print(f"=== {len(directional_stations)} DIRECTIONAL STATIONS ===\n")
print(f"{'Line':38s} {'Seq':>3s} {'Station':28s} {'Pat':>9s} {'Dir':>7s} {'Base':>16s}  {'StnLon':>8s} {'StnLat':>8s}  {'BaseLon':>8s} {'BaseLat':>8s}  {'dLon':>7s} {'dLat':>7s}  {'Actual':>9s}  {'Verdict'}")
print("-" * 200)

needs_rename = []

for ds in directional_stations:
    name = ds['name']
    direction = ds['direction']
    base = ds['base_name']
    pt = ds['pt']
    pattern = ds['pattern']
    
    # Find base position: prefer station named exactly base_name, fallback to town centroid
    base_pt = None
    base_source = ""
    
    if ds['base_positions']:
        base_pt = ds['base_positions'][0]
        base_source = "station"
    elif base in town_centroids:
        base_pt = town_centroids[base]
        base_source = "muni-centroid"
    elif base in shinkansen_pos:
        base_pt = shinkansen_pos[base]
        base_source = "shinkansen"
    
    if not base_pt:
        print(f"  {ds['line']:38s} {ds['seq']:3d} {name:28s} {pattern:>9s} {direction:>7s} {base:>16s}  {pt.x:8.4f} {pt.y:8.4f}  {'N/A':>8s} {'N/A':>8s}  {'N/A':>7s} {'N/A':>7s}  {'N/A':>9s}  NO BASE FOUND")
        continue
    
    dlon = pt.x - base_pt.x
    dlat = pt.y - base_pt.y
    
    # Determine actual direction
    # Use the dominant axis
    if abs(dlon) > abs(dlat):
        actual = 'East' if dlon > 0 else 'West'
    else:
        actual = 'North' if dlat > 0 else 'South'
    
    # Check if claimed direction matches
    dir_map = {'Higashi': 'East', 'Nishi': 'West', 'Minami': 'South', 'Kita': 'North'}
    claimed = dir_map.get(direction, '?')
    
    # Also check if the secondary axis contradicts strongly
    if direction == 'Higashi' and dlon <= 0:
        verdict = f"*** WRONG: East but base is at lon {base_pt.x:.4f}, station at {pt.x:.4f}"
        needs_rename.append(ds)
    elif direction == 'Nishi' and dlon >= 0:
        verdict = f"*** WRONG: West but base is at lon {base_pt.x:.4f}, station at {pt.x:.4f}"
        needs_rename.append(ds)
    elif direction == 'Minami' and dlat >= 0:
        verdict = f"*** WRONG: South but base is at lat {base_pt.y:.4f}, station at {pt.y:.4f}"
        needs_rename.append(ds)
    elif direction == 'Kita' and dlat <= 0:
        verdict = f"*** WRONG: North but base is at lat {base_pt.y:.4f}, station at {pt.y:.4f}"
        needs_rename.append(ds)
    else:
        # Direction is correct, but check if it's actually more in a different direction
        if claimed != actual and abs(dlon) > 0.005 and abs(dlat) > 0.005:
            verdict = f"OK but actually more {actual} (src: {base_source})"
        else:
            verdict = f"OK (src: {base_source})"
    
    print(f"  {ds['line']:38s} {ds['seq']:3d} {name:28s} {pattern:>9s} {direction:>7s} {base:>16s}  {pt.x:8.4f} {pt.y:8.4f}  {base_pt.x:8.4f} {base_pt.y:8.4f}  {dlon:+7.4f} {dlat:+7.4f}  {actual:>9s}  {verdict}")

print(f"\n=== SUMMARY ===")
print(f"  Total directional stations: {len(directional_stations)}")
print(f"  Wrong direction (need rename): {len(needs_rename)}")

if needs_rename:
    print(f"\n=== STATIONS NEEDING RENAME ===\n")
    for ds in needs_rename:
        print(f"  {ds['line']:38s} s{ds['seq']:02d}  {ds['name']:28s}  base={ds['base_name']:16s}  ({ds['pt'].x:.4f}, {ds['pt'].y:.4f})")

# Also specifically check Akita
print(f"\n=== AKITA SPECIFIC CHECK ===\n")
akita_stations = []
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'akita' in name.lower():
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        d = row.get('dist_from_chuo_km', 0)
        hub = row.get('is_hub', False)
        akita_stations.append((line, seq, name, pt, d, hub))
        print(f"  {line:38s} s{seq:02d}  {name:28s}  ({pt.x:.4f}, {pt.y:.4f})  d={d:.1f}km  hub={hub}")

# Check Shinkansen Akita position
if 'Akita' in shinkansen_pos:
    sk_pt = shinkansen_pos['Akita']
    print(f"\n  Shinkansen Akita: ({sk_pt.x:.4f}, {sk_pt.y:.4f})")
else:
    print(f"\n  No Shinkansen station named 'Akita' found")
    # Show all Shinkansen stations
    for name, pt in shinkansen_pos.items():
        if 'akita' in name.lower():
            print(f"  Shinkansen: {name} at ({pt.x:.4f}, {pt.y:.4f})")

# Check town centroid for Akita
if 'Akita' in town_centroids:
    tc = town_centroids['Akita']
    print(f"  Akita town centroid: ({tc.x:.4f}, {tc.y:.4f})")
