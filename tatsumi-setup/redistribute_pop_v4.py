import geopandas as gpd
import sys, math, re
sys.stdout.reconfigure(encoding='utf-8')

wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)

or_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

TARGET_POP = 8_259_189

# Build station list
all_stations = []
for _, row in or_stations.iterrows():
    all_stations.append({'name': str(row.get('name_en', '')).strip(), 'line': str(row.get('line_name', '')).strip(), 'system': 'OR', 'geometry': row.geometry})
for _, row in metro_stations.iterrows():
    name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
    all_stations.append({'name': name, 'line': str(row.get('line_id', '')).strip(), 'system': 'Metro', 'geometry': row.geometry})
for _, row in private_stations.iterrows():
    all_stations.append({'name': str(row.get('name_en', '')).strip(), 'line': str(row.get('line_name', '')).strip(), 'system': 'Private', 'geometry': row.geometry})

# Hub detection
THRESHOLD = 0.5
visited = set()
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
    lines = set(s['line'] for s in cluster)
    for s in cluster:
        s['n_lines'] = len(lines)

# ============================================================
# MODEL v4: Wider range, higher caps
# Okami is denser than Tokyo overall (19,300 vs 15,600/km²)
# So the range should be:
#   Core: 30,000-50,000/km² (Hong Kong density, but this is a megacity)
#   Inner: 20,000-30,000/km²
#   Outer: 12,000-20,000/km²
#   Suburban: 6,000-12,000/km²
# ============================================================

SYSTEM_WEIGHT = {'Metro': 500, 'OR': 400, 'Private': 300}

for s in all_stations:
    base = SYSTEM_WEIGHT[s['system']]
    hub_bonus = 0
    n = s.get('n_lines', 1)
    if n >= 2: hub_bonus += (n - 1) * 200
    if n >= 4: hub_bonus += 400
    if n >= 6: hub_bonus += 800
    if n >= 8: hub_bonus += 1200
    
    d = dist_km(s['geometry'], okami_chuo) if okami_chuo else 0
    distance_factor = max(0.6, 1.0 - (d / 80))
    s['gravity'] = (base + hub_bonus) * distance_factor

ZONE_MAP = {
    'Chuo': 'core', 'Chiyoda': 'core', 'Aoi': 'core', 'Tamade': 'core',
    'Nishi': 'inner', 'Sugamo': 'inner', 'Tama': 'inner', 'Rokumanji': 'inner',
    'Nagata': 'inner', 'Uonuma': 'inner',
    'Minato': 'outer', 'Higashi': 'outer', 'Minami': 'outer', 'Yanagimoto': 'outer',
    'Kita': 'suburban', 'Tatara': 'suburban', 'Kanda': 'suburban', 'Sakura': 'suburban',
    'Terao': 'suburban', 'Hineno': 'suburban',
}

# Commercial factor: core wards have lower RESIDENTIAL density
COMMERCIAL_FACTOR = {
    'core': 0.70,
    'inner': 0.95,
    'outer': 1.00,
    'suburban': 1.00
}

MAX_DENSITY = 50000
MIN_DENSITY = 5000

# Assign to wards
ward_data = {}
for idx, wrow in wards.iterrows():
    ward = str(wrow.get('ward', '')).strip()
    area = float(wrow.get('area_km2', 0) or 0)
    wgeom = wrow.geometry
    zone = ZONE_MAP.get(ward, 'outer')
    
    total_gravity = 0
    station_count = 0
    lines = set()
    for s in all_stations:
        if wgeom.contains(s['geometry']):
            total_gravity += s['gravity']
            station_count += 1
            lines.add(s['line'])
    
    ward_data[ward] = {
        'gravity': total_gravity,
        'stations': station_count,
        'lines': len(lines),
        'area': area,
        'zone': zone,
        'commercial_factor': COMMERCIAL_FACTOR[zone]
    }

# Calculate raw density — use LOGARITHMIC scaling to create more spread
import numpy as np
raw_densities = {}
for ward, wd in ward_data.items():
    gravity_density = wd['gravity'] / wd['area'] if wd['area'] > 0 else 0
    # Use sqrt to compress the range but still create differentiation
    raw = (MIN_DENSITY + math.sqrt(gravity_density) * 200) * wd['commercial_factor']
    raw = min(MAX_DENSITY, max(MIN_DENSITY, raw))
    raw_densities[ward] = raw

# Scale to target
total_pop_raw = sum(raw_densities[ward] * ward_data[ward]['area'] for ward in ward_data)
SCALE = TARGET_POP / total_pop_raw

scaled_densities = {}
for ward in ward_data:
    d = raw_densities[ward] * SCALE
    d = min(MAX_DENSITY, max(MIN_DENSITY, d))
    scaled_densities[ward] = d

# Rebalance after capping
for _ in range(10):
    total_pop_check = sum(scaled_densities[ward] * ward_data[ward]['area'] for ward in ward_data)
    diff = TARGET_POP - total_pop_check
    if abs(diff) < 100:
        break
    uncapped = [w for w in ward_data if MIN_DENSITY < scaled_densities[w] < MAX_DENSITY]
    if not uncapped:
        break
    total_uncapped_area = sum(ward_data[w]['area'] for w in uncapped)
    if total_uncapped_area > 0:
        for w in uncapped:
            new_d = scaled_densities[w] + diff / total_uncapped_area
            scaled_densities[w] = min(MAX_DENSITY, max(MIN_DENSITY, new_d))

# Print
print(f"{'Ward':<15s} {'Area':>6s} {'Zone':>8s} {'St':>4s} {'Lines':>5s} {'Pop':>10s} {'Dens':>8s}  Notes")
print("-" * 85)

total_pop = 0
for idx, wrow in wards.iterrows():
    ward = str(wrow.get('ward', '')).strip()
    wd = ward_data[ward]
    density = scaled_densities[ward]
    pop = int(round(density * wd['area']))
    
    notes = ''
    if density > 35000: notes = '*** VERY DENSE ***'
    elif density > 25000: notes = '** dense *'
    elif density < 8000: notes = 'low density'
    
    print(f"{ward:<15s} {wd['area']:>6.1f} {wd['zone']:>8s} {wd['stations']:>4d} {wd['lines']:>5d} {pop:>10,} {density:>8,.0f}  {notes}")
    
    wards.at[idx, 'population'] = pop
    wards.at[idx, 'density_per_km2'] = round(density, 1)
    wards.at[idx, 'station_count'] = wd['stations']
    total_pop += pop

print(f"\n  Total: {total_pop:,} (target: {TARGET_POP:,})")
wards.to_file(wards_path, driver='GPKG')
print(f"  Saved")

# Rankings
print(f"\n=== DENSITY RANKING ===")
sorted_wards = sorted(scaled_densities.items(), key=lambda x: -x[1])
for rank, (ward, d) in enumerate(sorted_wards, 1):
    wd = ward_data[ward]
    print(f"  {rank:2d}. {ward:<15s} {d:>8,.0f}/km²  ({wd['zone']:>8s}, {wd['stations']} stations, {wd['lines']} lines)")
