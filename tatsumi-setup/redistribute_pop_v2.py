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
# MODEL v2: Realistic density caps + commercial/residential split
#
# Key insight: In real Japanese cities, the densest RESIDENTIAL
# wards are around 30,000-35,000/km² (Nakano, Toshima in Tokyo).
# Commercial core wards (Chuo, Chiyoda) have lower residential
# but high daytime population.
#
# Model:
#   1. Each ward gets a "transit score" from stations
#   2. Core wards (near Chuo) are partially commercial (lower residential)
#   3. Density is capped at 40,000/km² for residential
#   4. Outer wards with low transit get minimum 3,000/km²
#   5. Scale to hit target
# ============================================================

# Classify wards: core, inner ring, outer ring, suburban
# Core: within 3km of Chuo
# Inner: 3-6km
# Outer: 6-10km
# Suburban: >10km

COMMERCIAL_FACTOR = {
    'core': 0.55,      # 55% of density is residential, 45% commercial (low residential pop)
    'inner': 0.80,     # 80% residential
    'outer': 0.90,     # 90% residential
    'suburban': 0.95   # 95% residential
}

MAX_DENSITY = 35000  # cap at 35,000/km² (Tokyo's densest residential)
MIN_DENSITY = 3000

# System weights (lower than v1 to avoid over-concentration)
SYSTEM_WEIGHT = {'Metro': 500, 'OR': 400, 'Private': 300}

# Calculate gravity per station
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

# Assign to wards
ward_data = {}
for idx, wrow in wards.iterrows():
    ward = str(wrow.get('ward', '')).strip()
    area = float(wrow.get('area_km2', 0) or 0)
    wgeom = wrow.geometry
    ward_centroid = wgeom.centroid
    
    d_center = dist_km(ward_centroid, okami_chuo) if okami_chuo else 0
    if d_center <= 3:
        zone = 'core'
    elif d_center <= 6:
        zone = 'inner'
    elif d_center <= 10:
        zone = 'outer'
    else:
        zone = 'suburban'
    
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
        'commercial_factor': COMMERCIAL_FACTOR[zone],
        'd_center': d_center
    }

# ============================================================
# Calculate density per ward
# density = (base + gravity_density) * commercial_factor
# Then cap at MAX_DENSITY and floor at MIN_DENSITY
# Scale to hit target
# ============================================================

# First pass: calculate raw density
raw_densities = {}
for ward, wd in ward_data.items():
    base = MIN_DENSITY  # baseline
    gravity_density = wd['gravity'] / wd['area'] if wd['area'] > 0 else 0
    raw = (base + gravity_density) * wd['commercial_factor']
    raw = min(MAX_DENSITY, max(MIN_DENSITY, raw))
    raw_densities[ward] = raw

# Scale to hit target
total_pop_raw = sum(raw_densities[ward] * ward_data[ward]['area'] for ward in ward_data)
SCALE = TARGET_POP / total_pop_raw

scaled_densities = {}
for ward in ward_data:
    d = raw_densities[ward] * SCALE
    d = min(MAX_DENSITY, max(MIN_DENSITY, d))
    scaled_densities[ward] = d

# Second scale pass (because capping may have changed total)
total_pop_check = sum(scaled_densities[ward] * ward_data[ward]['area'] for ward in ward_data)
diff = TARGET_POP - total_pop_check
# Distribute difference proportionally to uncapped wards
uncapped = [w for w in ward_data if scaled_densities[w] < MAX_DENSITY and scaled_densities[w] > MIN_DENSITY]
if uncapped and abs(diff) > 100:
    total_uncapped_area = sum(ward_data[w]['area'] for w in uncapped)
    if total_uncapped_area > 0:
        for w in uncapped:
            scaled_densities[w] += diff / total_uncapped_area

# Print results
print(f"{'Ward':<15s} {'Area':>6s} {'Zone':>8s} {'D_center':>8s} {'St':>4s} {'Lines':>5s} {'Pop':>10s} {'Dens':>8s}")
print("-" * 75)

total_pop = 0
for idx, wrow in wards.iterrows():
    ward = str(wrow.get('ward', '')).strip()
    wd = ward_data[ward]
    density = scaled_densities[ward]
    pop = int(round(density * wd['area']))
    
    print(f"{ward:<15s} {wd['area']:>6.1f} {wd['zone']:>8s} {wd['d_center']:>8.1f} {wd['stations']:>4d} {wd['lines']:>5d} {pop:>10,} {density:>8,.0f}")
    
    wards.at[idx, 'population'] = pop
    wards.at[idx, 'density_per_km2'] = round(density, 1)
    wards.at[idx, 'station_count'] = wd['stations']
    total_pop += pop

print(f"\n  Total: {total_pop:,} (target: {TARGET_POP:,})")
print(f"  Diff: {total_pop - TARGET_POP:,}")

wards.to_file(wards_path, driver='GPKG')
print(f"  Saved to {wards_path}")

# Comparison
print(f"\n=== DENSITY COMPARISON ===")
print(f"  Okami overall: {TARGET_POP/sum(float(w.get('area_km2',0) or 0) for _,w in wards.iterrows()):,.0f}/km²")
print(f"  Tokyo 23 wards: 15,600/km²")
print(f"  Osaka 24 wards: 12,200/km²")
print(f"  Densest ward: {max(scaled_densities, key=scaled_densities.get)} at {max(scaled_densities.values()):,.0f}/km²")
print(f"  Least dense: {min(scaled_densities, key=scaled_densities.get)} at {min(scaled_densities.values()):,.0f}/km²")
