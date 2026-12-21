import geopandas as gpd
import sys, math, re
from collections import defaultdict
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
wiki_base = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data'

or_stations = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')
wards = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI_WARDS.gpkg')
muns = gpd.read_file(f'{wiki_base}\\municipality_borders\\OK-01.gpkg')

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Build unified station list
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
# RIDERSHIP MODEL v2 — HUB-WEIGHTED
#
# Real Japanese reference:
#   Shinjuku (6+ lines): ~750,000/day
#   Tokyo Station (Shinkansen + multiple): ~450,000/day
#   Ikebukuro (4 lines): ~550,000/day
#   Yokohama (multiple lines): ~400,000/day
#   Major hub (3 lines): ~200,000-400,000/day
#   Mid-range station: ~50,000-150,000/day
#   Suburban station: ~10,000-50,000/day
#   Rural station: ~500-5,000/day
#
# Hub factor (EXPONENTIAL, not linear):
#   1 line:  1.0x
#   2 lines: 3.0x
#   3 lines: 6.0x
#   4 lines: 10.0x
#   5 lines: 15.0x
#   6 lines: 22.0x
#   7 lines: 30.0x
#   8 lines: 40.0x
#
# No nearby_count division — hubs SHOULD capture all surrounding pop
# ============================================================

# Hub factor table (exponential growth)
HUB_FACTORS = {1: 1.0, 2: 3.0, 3: 6.0, 4: 10.0, 5: 15.0, 6: 22.0, 7: 30.0, 8: 40.0}

def hub_factor(n_lines):
    if n_lines in HUB_FACTORS:
        return HUB_FACTORS[n_lines]
    if n_lines > 8:
        return 40.0 + (n_lines - 8) * 8
    return 1.0

CATCHMENT_RADIUS = {'Metro': 0.8, 'OR': 1.5, 'Private': 1.5}
USAGE_RATE = {'Metro': 0.40, 'OR': 0.25, 'Private': 0.20}

# Use nearest polygon matching (not just contains) to fix "Unknown" issue
# Build a spatial index for wards and municipalities
def get_density_at_point(pt):
    """Get population density at a point, checking wards then municipalities."""
    # Check wards first
    for _, wrow in wards.iterrows():
        if wrow.geometry.contains(pt) or wrow.geometry.distance(pt) < 0.001:
            return float(wrow.get('density_per_km2', 0) or 0), str(wrow.get('ward', '')).strip()
    
    # Check municipalities (use nearest if not contained)
    best_mun = None
    best_dist = 999
    for _, mrow in muns.iterrows():
        name = str(mrow.get('Name', '')).strip()
        ISLAND_NAMES = {'Chichijima', 'Hahajima', 'Ioto', 'Nishinoshima', 'Minamitorishima',
                        'Mukojima', 'Ototojima', 'Anijima', 'Meijima', 'Imotojima',
                        'Minamijima', 'Okinotorishima'}
        if name in ISLAND_NAMES:
            continue
        d = mrow.geometry.distance(pt)
        if d < best_dist:
            best_dist = d
            best_mun = mrow
    
    if best_mun is not None:
        return float(best_mun.get('density', 0) or 0), str(best_mun.get('Name', '')).strip()
    return 0, 'Unknown'

# Calculate ridership for each station
for s in all_stations:
    pt = s['geometry']
    radius = CATCHMENT_RADIUS[s['system']]
    catchment_area_km2 = math.pi * radius * radius
    
    density, area_name = get_density_at_point(pt)
    
    # Catchment population = density * catchment area
    # NO division by nearby_count — hubs capture full catchment
    catchment_pop = density * catchment_area_km2
    
    # Base ridership
    base_ridership = catchment_pop * USAGE_RATE[s['system']]
    
    # Hub factor (EXPONENTIAL)
    n_lines = s.get('n_lines', 1)
    hf = hub_factor(n_lines)
    
    # System factor
    d_center = dist_km(pt, okami_chuo) if okami_chuo else 0
    if s['system'] == 'Metro' and d_center < 5:
        system_factor = 1.2
    elif s['system'] == 'OR' and 'Main' in s['line']:
        system_factor = 1.1
    else:
        system_factor = 1.0
    
    daily_ridership = base_ridership * hf * system_factor
    
    # Cap: Shinjuku-level max, rural minimum
    daily_ridership = max(300, min(900000, daily_ridership))
    
    s['catchment_pop'] = int(catchment_pop)
    s['daily_ridership'] = int(daily_ridership)
    s['area_name'] = area_name
    s['d_center'] = d_center

# ============================================================
# DEDUPLICATE: If the same station name appears at the same location
# from different systems, merge them into one hub entry
# ============================================================

# Group by location (within 100m)
location_groups = defaultdict(list)
for i, s in enumerate(all_stations):
    # Round coordinates to ~100m precision
    key = (round(s['geometry'].x, 3), round(s['geometry'].y, 3))
    location_groups[key].append(i)

# For each group, keep the one with the highest ridership
# (which should be the one with the most lines / best hub factor)
keep_indices = set()
for key, indices in location_groups.items():
    if len(indices) == 1:
        keep_indices.add(indices[0])
    else:
        # Keep the one with highest ridership
        best = max(indices, key=lambda i: all_stations[i]['daily_ridership'])
        keep_indices.add(best)

deduped_stations = [all_stations[i] for i in sorted(keep_indices)]

# ============================================================
# RESULTS
# ============================================================

print(f"=== TOP 40 STATIONS BY DAILY RIDERSHIP ===\n")
print(f"{'#':>3s} {'Station':<30s} {'Sys':>7s} {'Lines':>5s} {'Daily':>9s}  {'Area':<15s} {'Dist':>5s}")
print("-" * 85)

sorted_stations = sorted(deduped_stations, key=lambda x: -x['daily_ridership'])
for rank, s in enumerate(sorted_stations[:40], 1):
    print(f"{rank:>3d} {s['name']:<30s} {s['system']:>7s} {s.get('n_lines',1):>5d} {s['daily_ridership']:>9,}  {s['area_name']:<15s} {s['d_center']:>5.1f}km")

# System totals
print(f"\n=== SYSTEM TOTALS (deduped) ===\n")
for system in ['Metro', 'OR', 'Private']:
    sys_stations = [s for s in deduped_stations if s['system'] == system]
    total_ridership = sum(s['daily_ridership'] for s in sys_stations)
    avg_ridership = total_ridership / len(sys_stations) if sys_stations else 0
    print(f"  {system:>7s}: {len(sys_stations):>4d} stations, {total_ridership:>10,} daily, {avg_ridership:>8,.0f} avg")

grand_total = sum(s['daily_ridership'] for s in deduped_stations)
print(f"\n  TOTAL: {len(deduped_stations)} stations, {grand_total:,} daily ridership")

# Ridership by municipality
print(f"\n=== RIDERSHIP BY MUNICIPALITY ===\n")
print(f"{'Municipality':<20s} {'Pop':>10s} {'St':>4s} {'Daily':>10s} {'Per cap':>8s}")
print("-" * 58)

mun_ridership = defaultdict(lambda: {'pop': 0, 'stations': 0, 'ridership': 0})
for s in deduped_stations:
    name = s['area_name']
    if name == 'Unknown':
        continue
    mun_ridership[name]['stations'] += 1
    mun_ridership[name]['ridership'] += s['daily_ridership']

# Add population
for _, mrow in muns.iterrows():
    mname = str(mrow.get('Name', '')).strip()
    ISLAND_NAMES = {'Chichijima', 'Hahajima', 'Ioto', 'Nishinoshima', 'Minamitorishima',
                    'Mukojima', 'Ototojima', 'Anijima', 'Meijima', 'Imotojima',
                    'Minamijima', 'Okinotorishima'}
    if mname in ISLAND_NAMES:
        continue
    if mname in mun_ridership:
        mun_ridership[mname]['pop'] = int(mrow.get('Okaiken_Cities_Table_Population', 0) or 0)
    elif mname == 'Okami':
        # Okami is split into wards — sum ward populations
        ward_pop = sum(int(w.get('population', 0) or 0) for _, w in wards.iterrows())
        # Find ward names in ridership
        for _, w in wards.iterrows():
            wname = str(w.get('ward', '')).strip()
            if wname in mun_ridership:
                mun_ridership[wname]['pop'] = int(w.get('population', 0) or 0)

# Print
for name in sorted(mun_ridership.keys(), key=lambda x: -mun_ridership[x]['ridership']):
    mr = mun_ridership[name]
    if mr['stations'] == 0 and mr['pop'] == 0:
        continue
    per_cap = mr['ridership'] / mr['pop'] if mr['pop'] > 0 else 0
    print(f"{name:<20s} {mr['pop']:>10,} {mr['stations']:>4d} {mr['ridership']:>10,} {per_cap:>8.2f}")

# Save
print(f"\n  Saving...")
ridership_gdf = gpd.GeoDataFrame(
    [{
        'name': s['name'],
        'line': s['line'],
        'system': s['system'],
        'n_lines': s.get('n_lines', 1),
        'daily_ridership': s['daily_ridership'],
        'catchment_pop': s['catchment_pop'],
        'area_name': s['area_name'],
        'd_center_km': round(s['d_center'], 2),
        'geometry': s['geometry']
    } for s in deduped_stations],
    crs=or_stations.crs
)
ridership_path = f'{base}\\Non OR Railways of Okaiken\\OKAMI_STATION_RIDERSHIP.gpkg'
ridership_gdf.to_file(ridership_path, driver='GPKG')
print(f"  Saved to {ridership_path}")
print(f"  Stations: {len(deduped_stations)} (was {len(all_stations)}, deduped {len(all_stations) - len(deduped_stations)} duplicates)")
