import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# Load wards
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)

# Load all stations
or_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

# Load Okami Chuo for distance reference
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

# ============================================================
# STEP 1: Calculate station gravity scores
# Each station contributes "gravity" to its ward based on:
#   - System type (metro > OR > private)
#   - Hub intensity (more lines = exponentially more gravity)
#   - Distance from center (closer = slightly more gravity)
# ============================================================

# First, count lines at each station (hub detection)
THRESHOLD = 0.5  # km

all_stations = []
for _, row in or_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'OR',
        'geometry': row.geometry
    })
for _, row in metro_stations.iterrows():
    import re
    name = str(row.get('name_en', '')).strip()
    name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', name)
    all_stations.append({
        'name': name,
        'line': str(row.get('line_id', '')).strip(),
        'system': 'Metro',
        'geometry': row.geometry
    })
for _, row in private_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'Private',
        'geometry': row.geometry
    })

# Cluster stations to find hubs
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
    n_lines = len(lines)
    
    # Assign hub score to each station in cluster
    for s in cluster:
        s['n_lines'] = n_lines

# System gravity weights
SYSTEM_WEIGHT = {
    'Metro': 1000,     # underground, highest capacity
    'OR': 800,          # public surface rail
    'Private': 600      # private surface rail
}

# Calculate gravity for each station
for s in all_stations:
    base = SYSTEM_WEIGHT[s['system']]
    hub_bonus = 0
    n = s.get('n_lines', 1)
    if n >= 2:
        hub_bonus = (n - 1) * 500
    if n >= 4:
        hub_bonus += 1000
    if n >= 6:
        hub_bonus += 2000
    if n >= 8:
        hub_bonus += 3000
    
    # Distance from center (small factor — closer = slightly more gravity)
    d = dist_km(s['geometry'], okami_chuo) if okami_chuo else 0
    distance_factor = max(0.5, 1.0 - (d / 100))  # 1.0 at center, 0.5 at 50km+
    
    s['gravity'] = (base + hub_bonus) * distance_factor

# ============================================================
# STEP 2: Assign station gravity to wards
# ============================================================

ward_gravity = {}
for idx, wrow in wards.iterrows():
    ward = str(wrow.get('ward', '')).strip()
    area = float(wrow.get('area_km2', 0) or 0)
    wgeom = wrow.geometry
    
    total_gravity = 0
    station_count = 0
    metro_count = 0
    or_count = 0
    private_count = 0
    lines = set()
    
    for s in all_stations:
        if wgeom.contains(s['geometry']):
            total_gravity += s['gravity']
            station_count += 1
            if s['system'] == 'Metro':
                metro_count += 1
            elif s['system'] == 'OR':
                or_count += 1
            else:
                private_count += 1
            lines.add(s['line'])
    
    ward_gravity[ward] = {
        'gravity': total_gravity,
        'stations': station_count,
        'metro': metro_count,
        'or': or_count,
        'private': private_count,
        'lines': len(lines),
        'area': area
    }

# ============================================================
# STEP 3: Distribute population
# Model: ward_pop = base_residential + transit_population
#   base_residential = area * BASE_DENSITY (people who don't live near stations)
#   transit_population = gravity * GRAVITY_SCALAR
# Scale so total = TARGET_POP
# ============================================================

BASE_DENSITY = 3000  # minimum 3,000/km² for areas without transit
# This gives base residential population for each ward
# The rest is distributed by gravity

total_base = sum(w['area'] * BASE_DENSITY for w in ward_gravity.values())
total_gravity = sum(w['gravity'] for w in ward_gravity.values())

# Population from transit = TARGET - base
transit_pop = TARGET_POP - total_base
GRAVITY_SCALAR = transit_pop / total_gravity if total_gravity > 0 else 0

print(f"=== POPULATION MODEL ===")
print(f"  Target: {TARGET_POP:,}")
print(f"  Base residential ({BASE_DENSITY}/km²): {total_base:,.0f}")
print(f"  Transit-distributed: {transit_pop:,.0f}")
print(f"  Gravity scalar: {GRAVITY_SCALAR:.2f}")
print(f"  Total gravity: {total_gravity:,.0f}")

# ============================================================
# STEP 4: Calculate and assign population per ward
# ============================================================

print(f"\n{'Ward':<15s} {'Area':>6s} {'Grav':>10s} {'St':>4s} {'Lines':>5s} {'Pop':>10s} {'Dens':>8s}")
print("-" * 65)

total_pop_check = 0
for idx, wrow in wards.iterrows():
    ward = str(wrow.get('ward', '')).strip()
    wd = ward_gravity[ward]
    
    base_pop = wd['area'] * BASE_DENSITY
    transit_pop_ward = wd['gravity'] * GRAVITY_SCALAR
    pop = int(round(base_pop + transit_pop_ward))
    
    density = pop / wd['area'] if wd['area'] > 0 else 0
    
    print(f"{ward:<15s} {wd['area']:>6.1f} {wd['gravity']:>10,.0f} {wd['stations']:>4d} {wd['lines']:>5d} {pop:>10,} {density:>8,.0f}")
    
    wards.at[idx, 'population'] = pop
    wards.at[idx, 'density_per_km2'] = round(density, 1)
    wards.at[idx, 'station_count'] = wd['stations']
    
    total_pop_check += pop

print(f"\n  Total: {total_pop_check:,} (target: {TARGET_POP:,})")

# Save
wards.to_file(wards_path, driver='GPKG')
print(f"  Saved to {wards_path}")

# ============================================================
# STEP 5: Show comparison to real Japanese wards
# ============================================================
print(f"\n=== COMPARISON TO REAL JAPANESE CITY WARDS ===")
print(f"  Okami Chiyoda:  {ward_gravity['Chiyoda']['area']:.1f} km², {int(wards[wards['ward']=='Chiyoda']['population'].iloc[0]):,} pop, {int(wards[wards['ward']=='Chiyoda']['population'].iloc[0])/ward_gravity['Chiyoda']['area']:,.0f}/km²")
print(f"  Tokyo Chiyoda:  11.7 km², 66,000 pop, 5,600/km² (low: Imperial Palace)")
print(f"  Tokyo Chuo:     10.2 km², 207,000 pop, 20,300/km²")
print(f"  Tokyo Minato:   20.4 km², 262,000 pop, 12,800/km²")
print(f"  Osaka Kita:     22.3 km², 130,000 pop, 5,800/km² (low: Umeda commercial)")
print(f"  Osaka Chuo:      8.9 km², 103,000 pop, 11,600/km²")
print(f"  Osaka Nishi:    17.7 km², 105,000 pop, 5,900/km²")
print(f"")
print(f"  Okami overall:  {sum(float(w.get('area_km2',0) or 0) for _,w in wards.iterrows()):.1f} km², {TARGET_POP:,} pop, {TARGET_POP/sum(float(w.get('area_km2',0) or 0) for _,w in wards.iterrows()):,.0f}/km²")
print(f"  Tokyo 23 wards: 622.3 km², 9,700,000 pop, 15,600/km²")
print(f"  Osaka 24 wards: 222.0 km², 2,700,000 pop, 12,200/km²")
