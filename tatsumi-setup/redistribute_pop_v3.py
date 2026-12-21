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
# MODEL v3: Better differentiation
#
# Reference points from real Japan:
#   Tokyo densest residential: Nakano 31,500, Toshima 21,800
#   Tokyo commercial core: Chuo 20,300, Chiyoda 5,600 (palace)
#   Tokyo moderate: Shinjuku 18,800, Shibuya 15,000
#   Tokyo outer: Setagaya 8,800, Ota 7,200
#   Osaka densest: Namba area ~18,000
#   Osaka outer: Nishi 5,900
#
# For Okami at 19,300/km² overall (denser than Tokyo):
#   Core commercial: 25,000-35,000/km²
#   Core residential: 30,000-40,000/km²
#   Inner ring: 20,000-28,000/km²
#   Outer ring: 12,000-20,000/km²
#   Suburban: 5,000-12,000/km²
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

# Ward zones (manually defined based on geography)
# Core: Chuo, Chiyoda, Aoi, Tamade (the heart of the city)
# Inner: Nishi, Sugamo, Tama, Rokumanji, Nagata, Uonuma
# Outer: Minato, Higashi, Minami, Yanagimoto
# Suburban: Kita, Tatara, Kanda, Sakura, Terao, Hineno

ZONE_MAP = {
    'Chuo': 'core', 'Chiyoda': 'core', 'Aoi': 'core', 'Tamade': 'core',
    'Nishi': 'inner', 'Sugamo': 'inner', 'Tama': 'inner', 'Rokumanji': 'inner',
    'Nagata': 'inner', 'Uonuma': 'inner',
    'Minato': 'outer', 'Higashi': 'outer', 'Minami': 'outer', 'Yanagimoto': 'outer',
    'Kita': 'suburban', 'Tatara': 'suburban', 'Kanda': 'suburban', 'Sakura': 'suburban',
    'Terao': 'suburban', 'Hineno': 'suburban',
}

# Commercial factor: core wards have lower RESIDENTIAL density
# (people work there but live elsewhere)
COMMERCIAL_FACTOR = {
    'core': 0.65,      # 65% of density is residential
    'inner': 0.90,     # 90% residential
    'outer': 0.95,     # 95% residential
    'suburban': 1.00   # 100% residential
}

MAX_DENSITY = 38000  # cap
MIN_DENSITY = 4000   # floor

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

# Calculate raw density
raw_densities = {}
for ward, wd in ward_data.items():
    # Base: 4,000/km² minimum
    # Gravity contribution: gravity / area
    # Apply commercial factor (reduces residential in core)
    gravity_density = wd['gravity'] / wd['area'] if wd['area'] > 0 else 0
    raw = (MIN_DENSITY + gravity_density) * wd['commercial_factor']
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
for _ in range(5):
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
print(f"{'Ward':<15s} {'Area':>6s} {'Zone':>8s} {'St':>4s} {'Lines':>5s} {'Pop':>10s} {'Dens':>8s}")
print("-" * 70)

total_pop = 0
for idx, wrow in wards.iterrows():
    ward = str(wrow.get('ward', '')).strip()
    wd = ward_data[ward]
    density = scaled_densities[ward]
    pop = int(round(density * wd['area']))
    
    print(f"{ward:<15s} {wd['area']:>6.1f} {wd['zone']:>8s} {wd['stations']:>4d} {wd['lines']:>5d} {pop:>10,} {density:>8,.0f}")
    
    wards.at[idx, 'population'] = pop
    wards.at[idx, 'density_per_km2'] = round(density, 1)
    wards.at[idx, 'station_count'] = wd['stations']
    total_pop += pop

print(f"\n  Total: {total_pop:,} (target: {TARGET_POP:,})")
print(f"  Diff: {total_pop - TARGET_POP:,}")

wards.to_file(wards_path, driver='GPKG')
print(f"  Saved")

# Comparison
print(f"\n=== COMPARISON ===")
print(f"  {'Ward':<15s} {'Density':>8s}  Real-world equivalent")
print(f"  {'Chiyoda':<15s} {scaled_densities['Chiyoda']:>8,.0f}  Tokyo Nakano (31,500)")
print(f"  {'Chuo':<15s} {scaled_densities['Chuo']:>8,.0f}  Tokyo Chuo (20,300)")
print(f"  {'Tamade':<15s} {scaled_densities['Tamade']:>8,.0f}  Tokyo Toshima (21,800)")
print(f"  {'Nagata':<15s} {scaled_densities['Nagata']:>8,.0f}  Tokyo Shinjuku (18,800)")
print(f"  {'Minami':<15s} {scaled_densities['Minami']:>8,.0f}  Tokyo Setagaya (8,800)")
print(f"  {'Kita':<15s} {scaled_densities['Kita']:>8,.0f}  Tokyo Ota (7,200)")
