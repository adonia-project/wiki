import geopandas as gpd
import sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
wiki_base = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data'

or_stations = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5c.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')
wards = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI_WARDS.gpkg')
muns = gpd.read_file(f'{wiki_base}\\municipality_borders\\OK-01.gpkg')

# Load OK-1 prefecture boundary for clipping
pref_boundary = gpd.read_file(f'{wiki_base}\\prefecture_borders\\Okaiken_Prefectures_Table_ISO_OK-01.gpkg')

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

ISLAND_NAMES = {'Chichijima', 'Hahajima', 'Ioto', 'Nishinoshima', 'Minamitorishima',
                'Mukojima', 'Ototojima', 'Anijima', 'Meijima', 'Imotojima',
                'Minamijima', 'Okinotorishima'}

# Filter municipalities to exclude islands
muns_mainland = muns[~muns['Name'].isin(ISLAND_NAMES)].copy()

# Get the prefecture geometry (union of all mainland municipalities)
pref_geom = muns_mainland.geometry.unary_union

# ============================================================
# FILTER STATIONS TO OK-1 ONLY
# ============================================================
# Only keep stations within ~50km of the prefecture boundary
# (some stations might be just outside but still serve OK-1)

def is_in_prefecture(pt, pref_geom, buffer_km=5):
    """Check if point is within the prefecture (with buffer)."""
    # Buffer in degrees (~5km)
    return pref_geom.buffer(0.05).contains(pt) or pref_geom.distance(pt) < 0.05

all_stations = []
for _, row in or_stations.iterrows():
    s = {'name': str(row.get('name_en', '')).strip(), 'line': str(row.get('line_name', '')).strip(), 'system': 'OR', 'geometry': row.geometry}
    if is_in_prefecture(row.geometry, pref_geom):
        all_stations.append(s)
for _, row in metro_stations.iterrows():
    name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
    s = {'name': name, 'line': str(row.get('line_code', '')).strip(), 'system': 'Metro', 'geometry': row.geometry}
    if is_in_prefecture(row.geometry, pref_geom):
        all_stations.append(s)
for _, row in private_stations.iterrows():
    s = {'name': str(row.get('name_en', '')).strip(), 'line': str(row.get('line_name', '')).strip(), 'system': 'Private', 'geometry': row.geometry}
    if is_in_prefecture(row.geometry, pref_geom):
        all_stations.append(s)

print(f"  Stations in OK-1: {len(all_stations)} (filtered from {len(or_stations)+len(metro_stations)+len(private_stations)})")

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
# DENSITY LOOKUP — simple loop, check wards then municipalities
# ============================================================

# Pre-build ward list
ward_list = []
for _, w in wards.iterrows():
    ward_list.append({
        'name': str(w.get('ward', '')).strip(),
        'density': float(w.get('density_per_km2', 0) or 0),
        'pop': int(w.get('population', 0) or 0),
        'geom': w.geometry
    })

# Pre-build municipality list
mun_list = []
for _, m in muns_mainland.iterrows():
    mun_list.append({
        'name': str(m.get('Name', '')).strip(),
        'density': float(m.get('density', 0) or 0),
        'pop': int(m.get('Okaiken_Cities_Table_Population', 0) or 0),
        'geom': m.geometry
    })

def get_density(pt):
    """Get density and area name for a point."""
    for w in ward_list:
        if w['geom'].contains(pt):
            return w['density'], w['name']
    for m in mun_list:
        if m['geom'].contains(pt):
            return m['density'], m['name']
    # Nearest municipality
    best = None
    best_d = 999
    for m in mun_list:
        d = m['geom'].distance(pt)
        if d < best_d:
            best_d = d
            best = m
    if best:
        return best['density'], best['name']
    return 0, 'Unknown'

# Assign density to each station
for s in all_stations:
    density, area_name = get_density(s['geometry'])
    s['density'] = density
    s['area_name'] = area_name

# ============================================================
# RIDERSHIP MODEL v3 — ADDITIVE HUB BONUS
#
# daily_ridership = local_catchment_ridership + hub_bonus
#
# local_catchment_ridership = catchment_pop * usage_rate
#   (NO hub multiplication — just people who live nearby)
#
# hub_bonus = fixed traffic from being a transfer/through station
#   1 line:     0
#   2 lines:   15,000
#   3 lines:   35,000
#   4 lines:   60,000
#   5 lines:   90,000
#   6 lines:  130,000
#   7 lines:  180,000
#   8 lines:  250,000
#
# This gives realistic numbers:
#   Okami Chuo (8 lines): ~250K hub + ~50K local = ~300K
#   Major hub (4 lines): ~60K hub + ~30K local = ~90K
#   Suburban (2 lines): ~15K hub + ~10K local = ~25K
#   Rural (1 line): ~0 hub + ~3K local = ~3K
# ============================================================

CATCHMENT_RADIUS = {'Metro': 0.8, 'OR': 1.5, 'Private': 1.5}
USAGE_RATE = {'Metro': 0.40, 'OR': 0.25, 'Private': 0.20}

HUB_BONUS = {1: 0, 2: 15000, 3: 35000, 4: 60000, 5: 90000, 6: 130000, 7: 180000, 8: 250000}

def get_hub_bonus(n_lines):
    if n_lines in HUB_BONUS:
        return HUB_BONUS[n_lines]
    if n_lines > 8:
        return 250000 + (n_lines - 8) * 30000
    return 0

ridership_results = []
for s in all_stations:
    system = s['system']
    n_lines = s.get('n_lines', 1)
    density = s.get('density', 0)
    area_name = s.get('area_name', 'Unknown')
    pt = s['geometry']

    radius = CATCHMENT_RADIUS[system]
    catchment_area_km2 = math.pi * radius * radius
    catchment_pop = density * catchment_area_km2

    local_ridership = catchment_pop * USAGE_RATE[system]
    hub_bonus = get_hub_bonus(n_lines)

    d_center = dist_km(pt, okami_chuo) if okami_chuo else 0
    if system == 'Metro' and d_center < 5:
        system_factor = 1.15
    elif system == 'OR' and 'Main' in s.get('line', ''):
        system_factor = 1.10
    else:
        system_factor = 1.0

    daily = (local_ridership + hub_bonus) * system_factor
    daily = max(300, min(800000, daily))

    ridership_results.append({
        'name': s['name'],
        'line': s['line'],
        'system': system,
        'n_lines': n_lines,
        'daily_ridership': int(daily),
        'local_ridership': int(local_ridership),
        'hub_bonus': hub_bonus,
        'catchment_pop': int(catchment_pop),
        'area_name': area_name,
        'd_center_km': round(d_center, 2),
        'geometry': pt
    })

# ============================================================
# DEDUPLICATE: Merge stations at the same location
# Keep the one with the highest ridership (usually the hub)
# ============================================================
location_groups = defaultdict(list)
for i, s in enumerate(ridership_results):
    key = (round(s['geometry'].x, 3), round(s['geometry'].y, 3))
    location_groups[key].append(i)

deduped = []
for key, indices in location_groups.items():
    if len(indices) == 1:
        deduped.append(ridership_results[indices[0]])
    else:
        # Merge: keep highest ridership, but sum the lines
        best = max(indices, key=lambda i: ridership_results[i]['daily_ridership'])
        merged = dict(ridership_results[best])
        # Count unique lines across all stations at this location
        all_lines = set()
        for i in indices:
            all_lines.add(ridership_results[i]['line'])
        merged['n_lines'] = len(all_lines)
        # Recalculate hub bonus with merged line count
        merged['hub_bonus'] = get_hub_bonus(len(all_lines))
        merged['daily_ridership'] = int((merged['local_ridership'] + merged['hub_bonus']) * 1.1)
        merged['daily_ridership'] = min(800000, merged['daily_ridership'])
        deduped.append(merged)

# ============================================================
# RESULTS
# ============================================================

deduped.sort(key=lambda x: -x['daily_ridership'])

print(f"\n=== TOP 40 STATIONS BY DAILY RIDERSHIP ===\n")
print(f"{'#':>3s} {'Station':<30s} {'Sys':>7s} {'Lines':>5s} {'Daily':>9s}  {'Local':>7s} {'Hub':>7s}  {'Area':<15s} {'Dist':>5s}")
print("-" * 100)

for rank, s in enumerate(deduped[:40], 1):
    print(f"{rank:>3d} {s['name']:<30s} {s['system']:>7s} {s['n_lines']:>5d} {s['daily_ridership']:>9,}  {s['local_ridership']:>7,} {s['hub_bonus']:>7,}  {s['area_name']:<15s} {s['d_center_km']:>5.1f}km")

# System totals
print(f"\n=== SYSTEM TOTALS ===\n")
for system in ['Metro', 'OR', 'Private']:
    sys_stations = [s for s in deduped if s['system'] == system]
    total = sum(s['daily_ridership'] for s in sys_stations)
    avg = total / len(sys_stations) if sys_stations else 0
    print(f"  {system:>7s}: {len(sys_stations):>4d} stations, {total:>10,} daily, {avg:>8,.0f} avg")

grand_total = sum(s['daily_ridership'] for s in deduped)
print(f"\n  TOTAL: {len(deduped)} stations, {grand_total:,} daily ridership")
print(f"  Per capita: {grand_total/17_184_181:.2f} trips/person/day")

# Ridership by municipality
print(f"\n=== RIDERSHIP BY MUNICIPALITY ===\n")
print(f"{'Municipality':<20s} {'Pop':>10s} {'St':>4s} {'Daily':>10s} {'Per cap':>8s}")
print("-" * 58)

mun_ridership = defaultdict(lambda: {'pop': 0, 'stations': 0, 'ridership': 0})
for s in deduped:
    if s['area_name'] and s['area_name'] != 'Unknown':
        mun_ridership[s['area_name']]['stations'] += 1
        mun_ridership[s['area_name']]['ridership'] += s['daily_ridership']

# Add population
for _, mrow in muns_mainland.iterrows():
    mname = str(mrow.get('Name', '')).strip()
    if mname in mun_ridership:
        mun_ridership[mname]['pop'] = int(mrow.get('Okaiken_Cities_Table_Population', 0) or 0)

# Ward populations for Okami
for _, w in wards.iterrows():
    wname = str(w.get('ward', '')).strip()
    if wname in mun_ridership:
        mun_ridership[wname]['pop'] = int(w.get('population', 0) or 0)

for name in sorted(mun_ridership.keys(), key=lambda x: -mun_ridership[x]['ridership']):
    mr = mun_ridership[name]
    if mr['stations'] == 0 and mr['pop'] == 0:
        continue
    per_cap = mr['ridership'] / mr['pop'] if mr['pop'] > 0 else 0
    print(f"{name:<20s} {mr['pop']:>10,} {mr['stations']:>4d} {mr['ridership']:>10,} {per_cap:>8.2f}")

# Save
ridership_gdf = gpd.GeoDataFrame(
    [{k: v for k, v in s.items() if k != 'line'} for s in deduped],
    crs=or_stations.crs
)
ridership_path = f'{base}\\Non OR Railways of Okaiken\\OKAMI_STATION_RIDERSHIP.gpkg'
ridership_gdf.to_file(ridership_path, driver='GPKG')
print(f"\n  Saved to {ridership_path}")
