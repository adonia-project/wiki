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

muns_mainland = muns[~muns['Name'].isin(ISLAND_NAMES)].copy()
pref_geom = muns_mainland.geometry.unary_union

def is_in_prefecture(pt, pref_geom, buffer_km=5):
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

# ============================================================
# HUB DETECTION — cluster stations within 0.5 km
# Assign each station a hub_id
# ============================================================
THRESHOLD = 0.5
hub_id = [0] * len(all_stations)
hub_counter = 0
for i in range(len(all_stations)):
    if hub_id[i] > 0:
        continue
    hub_counter += 1
    hub_id[i] = hub_counter
    for j in range(i+1, len(all_stations)):
        if hub_id[j] > 0:
            continue
        if dist_km(all_stations[i]['geometry'], all_stations[j]['geometry']) < THRESHOLD:
            hub_id[j] = hub_counter

# Count unique lines per hub
hub_lines = defaultdict(set)
for i, s in enumerate(all_stations):
    hub_lines[hub_id[i]].add((s['system'], s['line']))

for i, s in enumerate(all_stations):
    s['n_lines'] = len(hub_lines[hub_id[i]])
    s['hub_id'] = hub_id[i]

# ============================================================
# DENSITY LOOKUP
# ============================================================
ward_list = []
for _, w in wards.iterrows():
    ward_list.append({
        'name': str(w.get('ward', '')).strip(),
        'density': float(w.get('density_per_km2', 0) or 0),
        'pop': int(w.get('population', 0) or 0),
        'geom': w.geometry
    })

mun_list = []
for _, m in muns_mainland.iterrows():
    mun_list.append({
        'name': str(m.get('Name', '')).strip(),
        'density': float(m.get('density', 0) or 0),
        'pop': int(m.get('Okaiken_Cities_Table_Population', 0) or 0),
        'geom': m.geometry
    })

def get_density(pt):
    for w in ward_list:
        if w['geom'].contains(pt):
            return w['density'], w['name']
    for m in mun_list:
        if m['geom'].contains(pt):
            return m['density'], m['name']
    best = None; best_d = 999
    for m in mun_list:
        d = m['geom'].distance(pt)
        if d < best_d:
            best_d = d; best = m
    if best:
        return best['density'], best['name']
    return 0, 'Unknown'

for s in all_stations:
    density, area_name = get_density(s['geometry'])
    s['density'] = density
    s['area_name'] = area_name

# ============================================================
# RIDERSHIP MODEL v4b — HUB BONUS DISTRIBUTED BY LOCAL RIDERSHIP
#
# daily_ridership = local_ridership + hub_bonus_share
#
# Hub bonus is calculated ONCE per hub based on total lines.
# Then distributed among all stations at the hub proportional
# to their local ridership (proxy for line popularity).
#
# A station on a busy line gets a bigger share of the hub bonus.
# A station on a quiet line gets a smaller share.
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

# First pass: compute local ridership for all stations
for s in all_stations:
    system = s['system']
    density = s.get('density', 0)
    radius = CATCHMENT_RADIUS[system]
    catchment_area_km2 = math.pi * radius * radius
    catchment_pop = density * catchment_area_km2
    s['catchment_pop'] = catchment_pop
    s['local_ridership'] = catchment_pop * USAGE_RATE[system]
    s['d_center_km'] = dist_km(s['geometry'], okami_chuo) if okami_chuo else 0

# Group stations by hub
hub_stations = defaultdict(list)
for i, s in enumerate(all_stations):
    hub_stations[s['hub_id']].append(i)

# Compute hub bonus share for each station
# Share = local_ridership / sum(local_ridership at hub) * total_hub_bonus
hub_bonus_map = {}  # station index -> hub_bonus share
for hid, indices in hub_stations.items():
    n_lines = len(hub_lines[hid])
    total_hub_bonus = get_hub_bonus(n_lines)

    # Sum of local ridership at this hub
    total_local = sum(all_stations[i]['local_ridership'] for i in indices)

    for i in indices:
        if total_local > 0:
            share = all_stations[i]['local_ridership'] / total_local
            hub_bonus_map[i] = int(total_hub_bonus * share)
        else:
            hub_bonus_map[i] = 0

# Compute final ridership
ridership_results = []
for i, s in enumerate(all_stations):
    system = s['system']
    n_lines = s.get('n_lines', 1)

    local_ridership = s['local_ridership']
    hub_bonus = hub_bonus_map[i]

    d_center = s['d_center_km']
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
        'is_hub_main': False,  # no single main anymore
        'daily_ridership': int(daily),
        'local_ridership': int(local_ridership),
        'hub_bonus': hub_bonus,
        'catchment_pop': int(s['catchment_pop']),
        'area_name': s.get('area_name', 'Unknown'),
        'd_center_km': round(d_center, 2),
        'geometry': s['geometry']
    })

# ============================================================
# RESULTS
# ============================================================
ridership_results.sort(key=lambda x: -x['daily_ridership'])

print(f"\n=== TOP 40 STATIONS BY DAILY RIDERSHIP ===\n")
print(f"{'#':>3s} {'Station':<30s} {'Sys':>7s} {'Lines':>5s}       {'Daily':>9s}  {'Local':>7s} {'Hub':>7s}  {'Area':<15s} {'Dist':>5s}")
print("-" * 110)

for rank, s in enumerate(ridership_results[:40], 1):
    print(f"{rank:>3d} {s['name']:<30s} {s['system']:>7s} {s['n_lines']:>5d}       {s['daily_ridership']:>9,}  {s['local_ridership']:>7,} {s['hub_bonus']:>7,}  {s['area_name']:<15s} {s['d_center_km']:>5.1f}km")

# System totals
print(f"\n=== SYSTEM TOTALS ===\n")
for system in ['Metro', 'OR', 'Private']:
    sys_stations = [s for s in ridership_results if s['system'] == system]
    total = sum(s['daily_ridership'] for s in sys_stations)
    avg = total / len(sys_stations) if sys_stations else 0
    hub_bonus_total = sum(s['hub_bonus'] for s in sys_stations)
    print(f"  {system:>7s}: {len(sys_stations):>4d} stations, {total:>10,} daily, {avg:>8,.0f} avg  ({hub_bonus_total:,} hub bonus)")

grand_total = sum(s['daily_ridership'] for s in ridership_results)
print(f"\n  TOTAL: {len(ridership_results)} stations, {grand_total:,} daily ridership")
print(f"  Per capita: {grand_total/17_184_181:.2f} trips/person/day")

# Show hub bonus distribution for top hubs
print(f"\n=== HUB BONUS DISTRIBUTION (hubs with 3+ lines) ===\n")
for hid, indices in sorted(hub_stations.items(), key=lambda x: len(hub_lines[x[0]]), reverse=True):
    n = len(hub_lines[hid])
    if n < 3:
        continue
    total_bonus = get_hub_bonus(n)
    shares = [(all_stations[i]['name'], all_stations[i]['system'], hub_bonus_map[i]) for i in indices]
    print(f"  Hub {hid}: {n} lines, total bonus {total_bonus:,}")
    for name, sys_name, bonus in shares:
        print(f"    {name:<30s} {sys_name:>7s}  {bonus:>7,}")

# Ridership by municipality
print(f"\n=== RIDERSHIP BY MUNICIPALITY ===\n")
print(f"{'Municipality':<20s} {'Pop':>10s} {'St':>4s} {'Daily':>10s} {'Per cap':>8s}")
print("-" * 58)

mun_ridership = defaultdict(lambda: {'pop': 0, 'stations': 0, 'ridership': 0})
for s in ridership_results:
    if s['area_name'] and s['area_name'] != 'Unknown':
        mun_ridership[s['area_name']]['stations'] += 1
        mun_ridership[s['area_name']]['ridership'] += s['daily_ridership']

for _, mrow in muns_mainland.iterrows():
    mname = str(mrow.get('Name', '')).strip()
    if mname in mun_ridership:
        mun_ridership[mname]['pop'] = int(mrow.get('Okaiken_Cities_Table_Population', 0) or 0)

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
    [{k: v for k, v in s.items() if k != 'line'} for s in ridership_results],
    crs=or_stations.crs
)
ridership_path = f'{base}\\Non OR Railways of Okaiken\\OKAMI_STATION_RIDERSHIP.gpkg'
ridership_gdf.to_file(ridership_path, driver='GPKG')
print(f"\n  Saved to {ridership_path}")
