import geopandas as gpd
import sys, math, re, json
from collections import defaultdict
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# LOAD EVERYTHING
# ============================================================

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
wiki_base = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data'

# Stations
or_stations = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

# Wards (with population)
wards = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI_WARDS.gpkg')

# OK-1 municipalities (with population)
muns = gpd.read_file(f'{wiki_base}\\municipality_borders\\OK-01.gpkg')

# Lines for route length
or_lines = gpd.read_file(f'{base}\\OR Railways\\Okami City Netwrok.gpkg')
metro_lines = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg')
private_lines = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS.gpkg')

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# ============================================================
# PART 1: MUNICIPALITY ANALYSIS — OK-1 PREFECTURE
# How do the 35 municipalities relate to Okami?
# ============================================================

print("=" * 80)
print("PART 1: OK-1 PREFECTURE — MUNICIPALITY ANALYSIS")
print("=" * 80)

# Classify municipalities by relationship to Okami
# Core: Okami City itself
# Urban ring: directly adjacent, connected by metro or private rail
# Commuter belt: connected by OR, within 30km
# Rural: far out, sparse rail
# Islands: remote islands

mun_analysis = []
for _, row in muns.iterrows():
    name = str(row.get('Name', '')).strip()
    pop = int(row.get('Okaiken_Cities_Table_Population', 0) or 0)
    area = float(row.get('area_km2', 0) or 0)
    density = float(row.get('density', 0) or 0)
    geom = row.geometry
    
    # Distance from Okami Chuo to municipality centroid
    centroid = geom.centroid
    d = dist_km(centroid, okami_chuo) if okami_chuo else 0
    
    # Count stations in this municipality
    or_count = sum(1 for _, s in or_stations.iterrows() if geom.contains(s.geometry))
    metro_count = sum(1 for _, s in metro_stations.iterrows() if geom.contains(s.geometry))
    private_count = sum(1 for _, s in private_stations.iterrows() if geom.contains(s.geometry))
    total_stations = or_count + metro_count + private_count
    
    # Count lines
    lines = set()
    for _, s in or_stations.iterrows():
        if geom.contains(s.geometry):
            lines.add(str(s.get('line_name', '')).strip())
    for _, s in metro_stations.iterrows():
        if geom.contains(s.geometry):
            lines.add(str(s.get('line_id', '')).strip())
    for _, s in private_stations.iterrows():
        if geom.contains(s.geometry):
            lines.add(str(s.get('line_name', '')).strip())
    
    # Skip remote islands entirely
    ISLAND_NAMES = {'Chichijima', 'Hahajima', 'Ioto', 'Nishinoshima', 'Minamitorishima',
                    'Mukojima', 'Ototojima', 'Anijima', 'Meijima', 'Imotojima',
                    'Minamijima', 'Okinotorishima'}
    if name in ISLAND_NAMES:
        continue
    
    # Classify
    if name == 'Okami':
        zone = 'CORE'
    elif total_stations >= 10:
        zone = 'URBAN RING'
    elif total_stations >= 3:
        zone = 'COMMUTER BELT'
    elif total_stations >= 1:
        zone = 'RURAL'
    else:
        zone = 'NO RAIL'
    
    mun_analysis.append({
        'name': name, 'pop': pop, 'area': area, 'density': density,
        'd_center': d, 'stations': total_stations, 'lines': len(lines),
        'or': or_count, 'metro': metro_count, 'private': private_count,
        'zone': zone
    })

# Sort by population
mun_analysis.sort(key=lambda x: -x['pop'])

print(f"\n{'Municipality':<20s} {'Zone':<15s} {'Pop':>10s} {'Area':>6s} {'Dens':>8s} {'Dist':>5s} {'St':>4s} {'Lines':>5s}")
print("-" * 80)
total_pref_pop = 0
for m in mun_analysis:
    print(f"{m['name']:<20s} {m['zone']:<15s} {m['pop']:>10,} {m['area']:>6.1f} {m['density']:>8,.0f} {m['d_center']:>5.1f} {m['stations']:>4d} {m['lines']:>5d}")
    total_pref_pop += m['pop']

print(f"\n  Total prefecture population: {total_pref_pop:,}")
print(f"  Okami City share: {mun_analysis[0]['pop']:,} ({mun_analysis[0]['pop']/total_pref_pop*100:.1f}%)")
print(f"  Non-Okami: {total_pref_pop - mun_analysis[0]['pop']:,} ({(total_pref_pop - mun_analysis[0]['pop'])/total_pref_pop*100:.1f}%)")

# Zone summary
print(f"\n=== ZONE SUMMARY ===")
for zone in ['CORE', 'URBAN RING', 'COMMUTER BELT', 'RURAL', 'NO RAIL']:
    z_muns = [m for m in mun_analysis if m['zone'] == zone]
    if not z_muns:
        continue
    z_pop = sum(m['pop'] for m in z_muns)
    z_area = sum(m['area'] for m in z_muns)
    z_stations = sum(m['stations'] for m in z_muns)
    print(f"  {zone:<15s}  {len(z_muns):>2d} municipalities  {z_pop:>10,} pop  {z_area:>7.1f} km²  {z_stations:>3d} stations  {z_pop/z_area:>8,.0f}/km²")

# ============================================================
# PART 2: PER-STATION RIDERSHIP MODEL
# ============================================================

print("\n" + "=" * 80)
print("PART 2: PER-STATION RIDERSHIP MODEL")
print("=" * 80)

# Build unified station list
all_stations = []
for _, row in or_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'OR',
        'geometry': row.geometry
    })
for _, row in metro_stations.iterrows():
    name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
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

# Hub detection (cluster stations within 500m)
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
# RIDERSHIP MODEL
#
# Each station has a catchment area:
#   Metro: 800m radius (walkable, underground)
#   OR/Private: 1.5km radius (surface, wider catchment)
#
# Population in catchment comes from:
#   - Ward density (if inside Okami City wards)
#   - Municipal density (if outside Okami City)
#
# Daily ridership = catchment_pop * usage_rate * hub_factor * system_factor
#
# Usage rates (fraction of catchment pop that uses the station daily):
#   Metro: 0.40 (high frequency, walkable)
#   OR: 0.25 (commuter-oriented)
#   Private: 0.20 (commuter-oriented)
#
# Hub factor: 1 + (n_lines - 1) * 0.4
#   (transfer passengers add to ridership)
#
# System factor:
#   Metro in core: 1.2 (all-day usage, commercial + residential)
#   Metro in suburban: 1.0
#   OR main line: 1.1 (express service)
#   Private: 1.0
#
# Caps:
#   Maximum: 800,000/day (Shinjuku-level)
#   Minimum: 500/day (rural)
# ============================================================

CATCHMENT_RADIUS = {
    'Metro': 0.8,    # km
    'OR': 1.5,       # km
    'Private': 1.5   # km
}

USAGE_RATE = {
    'Metro': 0.40,
    'OR': 0.25,
    'Private': 0.20
}

# For each station, calculate catchment population
# Method: find which ward/municipality the station is in,
# then estimate population within the catchment circle

# Pre-compute ward and municipality lookups
def get_density_at_point(pt):
    """Get population density at a point, from wards or municipalities."""
    # Check wards first (Okami City)
    for _, wrow in wards.iterrows():
        if wrow.geometry.contains(pt):
            return float(wrow.get('density_per_km2', 0) or 0), 'ward', str(wrow.get('ward', '')).strip()
    
    # Check municipalities
    for _, mrow in muns.iterrows():
        if mrow.geometry.contains(pt):
            return float(mrow.get('density', 0) or 0), 'municipality', str(mrow.get('Name', '')).strip()
    
    return 0, 'none', ''

# Calculate catchment population for each station
# For overlapping catchments, each station gets a share of the population
# Simplified: just use the density at the station * catchment area
# (This overcounts for overlapping stations, but the hub factor compensates)

for s in all_stations:
    pt = s['geometry']
    radius = CATCHMENT_RADIUS[s['system']]
    catchment_area_km2 = math.pi * radius * radius
    
    density, area_type, area_name = get_density_at_point(pt)
    
    # Catchment population = density * catchment area
    # But account for overlapping stations by dividing by nearby station count
    nearby_count = 0
    for s2 in all_stations:
        if dist_km(pt, s2['geometry']) < radius:
            nearby_count += 1
    
    # Each station gets 1/nearby_count of the catchment
    catchment_pop = density * catchment_area_km2 / max(1, nearby_count)
    
    # Base ridership
    usage_rate = USAGE_RATE[s['system']]
    base_ridership = catchment_pop * usage_rate
    
    # Hub factor
    n_lines = s.get('n_lines', 1)
    hub_factor = 1 + (n_lines - 1) * 0.4
    
    # System factor
    d_center = dist_km(pt, okami_chuo) if okami_chuo else 0
    if s['system'] == 'Metro' and d_center < 5:
        system_factor = 1.2  # all-day usage in core
    elif s['system'] == 'OR' and 'Main' in s['line']:
        system_factor = 1.1  # express service
    else:
        system_factor = 1.0
    
    # Through-service bonus: stations at line terminus get less
    # (end of line passengers can only go one direction)
    # Skip this for now — too complex without sequence data
    
    daily_ridership = base_ridership * hub_factor * system_factor
    
    # Cap
    daily_ridership = max(500, min(800000, daily_ridership))
    
    s['catchment_pop'] = int(catchment_pop)
    s['daily_ridership'] = int(daily_ridership)
    s['area_type'] = area_type
    s['area_name'] = area_name
    s['d_center'] = d_center

# ============================================================
# RESULTS
# ============================================================

# Top 30 stations by ridership
print(f"\n=== TOP 30 STATIONS BY DAILY RIDERSHIP ===\n")
print(f"{'Station':<30s} {'System':>7s} {'Lines':>5s} {'Daily':>8s}  {'Area':<15s} {'Dist':>5s}")
print("-" * 80)

sorted_stations = sorted(all_stations, key=lambda x: -x['daily_ridership'])
for s in sorted_stations[:30]:
    print(f"{s['name']:<30s} {s['system']:>7s} {s.get('n_lines',1):>5d} {s['daily_ridership']:>8,}  {s['area_name']:<15s} {s['d_center']:>5.1f}km")

# System totals
print(f"\n=== SYSTEM TOTALS ===\n")
for system in ['Metro', 'OR', 'Private']:
    sys_stations = [s for s in all_stations if s['system'] == system]
    total_ridership = sum(s['daily_ridership'] for s in sys_stations)
    avg_ridership = total_ridership / len(sys_stations) if sys_stations else 0
    print(f"  {system:>7s}: {len(sys_stations):>4d} stations, {total_ridership:>10,} daily total, {avg_ridership:>8,.0f} avg/station")

grand_total = sum(s['daily_ridership'] for s in all_stations)
print(f"\n  TOTAL: {len(all_stations)} stations, {grand_total:,} daily ridership")

# Ridership by municipality
print(f"\n=== RIDERSHIP BY MUNICIPALITY ===\n")
print(f"{'Municipality':<20s} {'Pop':>10s} {'Stations':>8s} {'Daily':>10s} {'Per capita':>10s}")
print("-" * 65)

mun_ridership = defaultdict(lambda: {'pop': 0, 'stations': 0, 'ridership': 0})
for s in all_stations:
    if s['area_type'] == 'ward':
        mun_name = 'Okami (city wards)'
    elif s['area_type'] == 'municipality':
        mun_name = s['area_name']
    else:
        mun_name = 'Unknown'
    
    mun_ridership[mun_name]['stations'] += 1
    mun_ridership[mun_name]['ridership'] += s['daily_ridership']

# Add population data
for m in mun_analysis:
    if m['name'] in mun_ridership:
        mun_ridership[m['name']]['pop'] = m['pop']
    elif m['name'] == 'Okami':
        mun_ridership['Okami (city wards)']['pop'] = m['pop']

for mun_name in sorted(mun_ridership.keys(), key=lambda x: -mun_ridership[x]['ridership']):
    mr = mun_ridership[mun_name]
    if mr['stations'] == 0:
        continue
    per_capita = mr['ridership'] / mr['pop'] if mr['pop'] > 0 else 0
    print(f"{mun_name:<20s} {mr['pop']:>10,} {mr['stations']:>8d} {mr['ridership']:>10,} {per_capita:>10.2f}")

# Save station ridership to a new GeoPackage
print(f"\n  Saving station ridership data...")
ridership_gdf = gpd.GeoDataFrame(
    [{
        'name': s['name'],
        'line': s['line'],
        'system': s['system'],
        'n_lines': s.get('n_lines', 1),
        'daily_ridership': s['daily_ridership'],
        'catchment_pop': s['catchment_pop'],
        'area_type': s['area_type'],
        'area_name': s['area_name'],
        'd_center_km': round(s['d_center'], 2),
        'geometry': s['geometry']
    } for s in all_stations],
    crs=or_stations.crs
)
ridership_path = f'{base}\\Non OR Railways of Okaiken\\OKAMI_STATION_RIDERSHIP.gpkg'
ridership_gdf.to_file(ridership_path, driver='GPKG')
print(f"  Saved to {ridership_path}")
