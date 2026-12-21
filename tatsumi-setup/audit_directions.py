import geopandas as gpd
from shapely.geometry import Point
import sys, re, random
sys.stdout.reconfigure(encoding='utf-8')

# Read v5b (has the creative replacements already applied)
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(stations_path, layer='OR Stations')

okami_chuo = Point(158.2398, -16.7422)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

# Find all stations with directional prefixes
# Match: Higashi-, Nishi-, Minami-, Kita- as prefix
directional_stations = []
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line_name = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    pt = row.geometry
    
    match = re.match(r'^(Higashi|Nishi|Minami|Kita)-(.+)', name)
    if match:
        direction = match.group(1)
        base_name = match.group(2)
        directional_stations.append({
            'idx': idx,
            'line': line_name,
            'seq': seq,
            'name': name,
            'direction': direction,
            'base_name': base_name,
            'pt': pt,
            'lon': pt.x,
            'lat': pt.y,
        })

print(f"=== AUDIT: {len(directional_stations)} DIRECTIONAL STATIONS ===\n")
print(f"{'Line':40s} {'Seq':>4s} {'Station':30s} {'Dir':>7s} {'Base':>20s}  {'Lon':>8s} {'Lat':>8s}  {'Verdict'}")
print("-" * 150)

# For each directional station, check if the direction makes sense
# The direction should match the station's geographic position relative to the base name's location
# 
# Logic:
# 1. Find the "base" station (the one without a directional prefix that has the same base name)
# 2. Check if this station is actually in the direction it claims
#    - Higashi (East) = higher longitude
#    - Nishi (West) = lower longitude  
#    - Minami (South) = lower latitude (remember: southern hemisphere, but still south = lower lat)
#    - Kita (North) = higher latitude

# Build a lookup of all station names -> positions
name_to_positions = {}
for _, row in stations.iterrows():
    n = str(row.get('name_en', '')).strip()
    if n:
        if n not in name_to_positions:
            name_to_positions[n] = []
        name_to_positions[n].append(row.geometry)

# Also check: for directional stations, is the base name (without prefix) a real station?
# And does the direction match?

wrong_direction = []

for ds in directional_stations:
    base = ds['base_name']
    direction = ds['direction']
    pt = ds['pt']
    
    # Find the base station (without prefix)
    base_positions = name_to_positions.get(base, [])
    
    verdict = ""
    is_wrong = False
    
    if not base_positions:
        # No base station found — check if it's a municipality name
        # Can't verify direction, mark as "CHECK"
        verdict = "NO BASE — can't verify"
    else:
        # Compare position to the base station
        base_pt = base_positions[0]  # use first match
        
        dlon = pt.x - base_pt.x  # positive = east, negative = west
        dlat = pt.y - base_pt.y  # positive = north, negative = south
        
        expected_dir = None
        if direction == 'Higashi':
            expected_dir = 'E'
            if dlon <= 0:
                is_wrong = True
                verdict = f"*** WRONG: claims East but base is at lon {base_pt.x:.4f}, station at lon {pt.x:.4f} (west!)"
        elif direction == 'Nishi':
            expected_dir = 'W'
            if dlon >= 0:
                is_wrong = True
                verdict = f"*** WRONG: claims West but base is at lon {base_pt.x:.4f}, station at lon {pt.x:.4f} (east!)"
        elif direction == 'Minami':
            expected_dir = 'S'
            if dlat >= 0:
                is_wrong = True
                verdict = f"*** WRONG: claims South but base is at lat {base_pt.y:.4f}, station at lat {pt.y:.4f} (north!)"
        elif direction == 'Kita':
            expected_dir = 'N'
            if dlat <= 0:
                is_wrong = True
                verdict = f"*** WRONG: claims North but base is at lat {base_pt.y:.4f}, station at lat {pt.y:.4f} (south!)"
        
        if not is_wrong:
            verdict = f"OK ({direction} of {base}: dlon={dlon:+.4f}, dlat={dlat:+.4f})"
    
    if is_wrong:
        wrong_direction.append(ds)
    
    print(f"  {ds['line']:40s} {ds['seq']:4d} {ds['name']:30s} {ds['direction']:>7s} {ds['base_name']:>20s}  {ds['lon']:8.4f} {ds['lat']:8.4f}  {verdict}")

print(f"\n=== SUMMARY ===")
print(f"  Total directional stations: {len(directional_stations)}")
print(f"  Wrong direction: {len(wrong_direction)}")
print(f"  No base to verify: {len([d for d in directional_stations if 'NO BASE' in d.get('verdict', '')])}")

# List wrong ones
if wrong_direction:
    print(f"\n=== WRONG DIRECTION STATIONS (to be renamed) ===\n")
    for ds in wrong_direction:
        print(f"  {ds['line']:40s} s{ds['seq']:02d}  {ds['name']:30s}  ({ds['lon']:.4f}, {ds['lat']:.4f})")
