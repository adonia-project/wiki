import geopandas as gpd
import pandas as pd
import os, sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
wiki_base = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data'

# ============================================================
# LOAD ALL STATION DATA
# ============================================================
or_stations = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5c.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')
wards = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI_WARDS.gpkg')

# ============================================================
# LOAD ALL PREFECTURE BOUNDARIES AND MUNICIPALITIES
# ============================================================
print("Loading prefecture boundaries...")
pref_dir = f'{wiki_base}\\prefecture_borders'
mun_dir = f'{wiki_base}\\municipality_borders'

all_prefs = []
all_muns = []
ISLAND_NAMES = {'Chichijima', 'Hahajima', 'Ioto', 'Nishinoshima', 'Minamitorishima',
                'Mukojima', 'Ototojima', 'Anijima', 'Meijima', 'Imotojima',
                'Minamijima', 'Okinotorishima'}

for f in sorted(os.listdir(pref_dir)):
    if not f.endswith('.gpkg'): continue
    pref = gpd.read_file(f'{pref_dir}\\{f}')
    all_prefs.append(pref)

pref_gdf = pd.concat(all_prefs, ignore_index=True) if all_prefs else None
# Reproject to EPSG:4326 if needed (prefecture borders are in World Robinson)
if pref_gdf.crs != 'EPSG:4326':
    pref_gdf = gpd.GeoDataFrame(pref_gdf, geometry='geometry', crs=pref_gdf.crs).to_crs('EPSG:4326')
pref_geoms = {row['Prefecture_Name']: row.geometry for _, row in pref_gdf.iterrows()}

print("Loading municipality boundaries...")
for f in sorted(os.listdir(mun_dir)):
    if not f.endswith('.gpkg'): continue
    if 'OEGSTGEEST' in f: continue
    mun = gpd.read_file(f'{mun_dir}\\{f}')
    mun = mun[~mun['Name'].isin(ISLAND_NAMES)].copy()
    all_muns.append(mun)

mun_gdf = pd.concat(all_muns, ignore_index=True) if all_muns else None
print(f"  {len(mun_gdf)} municipalities across {len(pref_gdf)} prefectures")

# ============================================================
# COLLECT ALL STATIONS (ALL SYSTEMS, ALL PREFECTURES)
# ============================================================
okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

def base_name(n):
    return re.sub(r'\s*\([A-Z]{1,2}\)$', '', n).strip()

all_stations = []

# OR stations — have prefecture data
for _, row in or_stations.iterrows():
    pref = str(row.get('prefecture', '')).strip()
    shink = str(row.get('shinkansen_interchange', '')).strip()
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'base': base_name(str(row.get('name_en', ''))),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'OR',
        'geometry': row.geometry,
        'prefecture': pref,
        'municipality': str(row.get('municipality', '')).strip(),
        'shinkansen': shink if shink else None,
    })

# Metro stations — all in Okami
for _, row in metro_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'base': base_name(str(row.get('name_en', ''))),
        'line': str(row.get('line_code', '')).strip(),
        'system': 'Metro',
        'geometry': row.geometry,
        'prefecture': 'Okami Metropolis',
        'municipality': 'Okami',
        'shinkansen': None,
    })

# Private stations — need to determine prefecture by geometry
print("Determining prefectures for Private stations...")
for _, row in private_stations.iterrows():
    pt = row.geometry
    pref = ''
    for pname, pgeom in pref_geoms.items():
        if pgeom.contains(pt) or pgeom.buffer(0.02).contains(pt):
            pref = pname
            break
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'base': base_name(str(row.get('name_en', ''))),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'Private',
        'geometry': pt,
        'prefecture': pref,
        'municipality': '',
        'shinkansen': None,
    })

print(f"Total stations: {len(all_stations)}")
print(f"  Metro: {sum(1 for s in all_stations if s['system']=='Metro')}")
print(f"  Private: {sum(1 for s in all_stations if s['system']=='Private')}")
print(f"  OR: {sum(1 for s in all_stations if s['system']=='OR')}")
print(f"  Prefecture distribution:")
pref_counts = defaultdict(int)
for s in all_stations:
    pref_counts[s['prefecture'] or 'Unknown'] += 1
for p, c in sorted(pref_counts.items(), key=lambda x: -x[1]):
    print(f"    {p}: {c}")

# ============================================================
# HUB DETECTION — group by station name, then proximity (100m)
# Same station name = same hub (multiple lines at same station)
# Different name within 100m = same hub (physically connected)
# Different name > 100m = different station (not a hub together)
# ============================================================
print("\nDetecting hubs...")
THRESHOLD = 0.1  # 100m — only physically connected stations
hub_id = [0] * len(all_stations)
hub_counter = 0

# First pass: group by base name
name_to_hub = {}
for i, s in enumerate(all_stations):
    bname = s['base'].lower()
    if bname in name_to_hub:
        hub_id[i] = name_to_hub[bname]
    else:
        hub_counter += 1
        hub_id[i] = hub_counter
        name_to_hub[bname] = hub_counter

# Second pass: merge hubs that are within 100m (physically connected stations with different names)
# e.g., "Okami Chuo" (OR) and "Okami Chuo" (Metro) already merged by name
# But "Hozumi-Oiwake" (OR) and "Hozumioiwake" (Metro) might need proximity merge
merge_map = {}  # old hub_id -> new hub_id
for i in range(len(all_stations)):
    if hub_id[i] in merge_map:
        continue
    for j in range(i+1, len(all_stations)):
        if hub_id[j] == hub_id[i] or hub_id[j] in merge_map:
            continue
        if dist_km(all_stations[i]['geometry'], all_stations[j]['geometry']) < THRESHOLD:
            # Merge hub j into hub i
            merge_map[hub_id[j]] = hub_id[i]

# Apply merges
for i in range(len(all_stations)):
    h = hub_id[i]
    while h in merge_map:
        h = merge_map[h]
    hub_id[i] = h

hub_lines = defaultdict(set)
for i, s in enumerate(all_stations):
    hub_lines[hub_id[i]].add((s['system'], s['line']))

for i, s in enumerate(all_stations):
    s['n_lines'] = len(hub_lines[hub_id[i]])
    s['hub_id'] = hub_id[i]

# ============================================================
# DENSITY / CATCHMENT LOOKUP
# ============================================================
print("Building density lookup...")

# Ward list (Okami city)
ward_list = []
for _, w in wards.iterrows():
    ward_list.append({
        'name': str(w.get('ward', '')).strip(),
        'density': float(w.get('density_per_km2', 0) or 0),
        'pop': int(w.get('population', 0) or 0),
        'geom': w.geometry
    })

# Municipality list (all prefectures)
mun_list = []
for _, m in mun_gdf.iterrows():
    mun_list.append({
        'name': str(m.get('Name', '')).strip(),
        'density': float(m.get('density', 0) or 0),
        'pop': int(m.get('Okaiken_Cities_Table_Population', 0) or 0),
        'geom': m.geometry,
        'prefecture': str(m.get('Prefecture_Name', '')).strip(),
    })

# Prefecture data for non-Okami catchment
pref_data = {}
for _, row in pref_gdf.iterrows():
    pname = str(row.get('Prefecture_Name', '')).strip()
    pref_data[pname] = {
        'pop': int(row.get('POPULATION__2026_', 0) or 0),
        'area': float(row.get('Area_km2', 0) or 0),
        'density': float(row.get('Density', 0) or 0),
    }

def get_density_and_area(pt):
    """Get density and area name for a point."""
    for w in ward_list:
        if w['geom'].contains(pt):
            return w['density'], w['name'], 'ward'
    for m in mun_list:
        if m['geom'].contains(pt):
            return m['density'], m['name'], 'municipality'
    # Nearest municipality
    best = None; best_d = 999
    for m in mun_list:
        d = m['geom'].distance(pt)
        if d < best_d:
            best_d = d; best = m
    if best:
        return best['density'], best['name'], 'municipality'
    return 0, 'Unknown', 'unknown'

# Count stations per prefecture (for prefecture-level catchment)
pref_station_counts = defaultdict(int)
for s in all_stations:
    pref = s['prefecture']
    if pref and pref != 'Okami Metropolis':
        pref_station_counts[pref] += 1
    elif pref == 'Okami Metropolis' and s['municipality'] != 'Okami':
        pref_station_counts['Okami Metropolis (outside)'] += 1

print(f"  Prefecture station counts: {dict(pref_station_counts)}")

# ============================================================
# RIDERSHIP MODEL v5 — REGIONAL, PROPORTIONAL HUB BONUS
# ============================================================
print("Computing ridership...")

CATCHMENT_RADIUS = {'Metro': 1.0, 'OR': 2.0, 'Private': 1.5}
USAGE_RATE = {'Metro': 0.50, 'OR': 0.35, 'Private': 0.25}

# Hub bonus scaled to match real-world Tokyo benchmarks:
#   Shinjuku (6+ operators): ~667K JR East alone, 2.7M all operators
#   Tokyo Station (5+ operators): 435K JR East
#   Major Yamanote hub (3-4 lines): 200-300K
#   Regular station (1 line): 50-100K
HUB_BONUS = {1: 0, 2: 50000, 3: 120000, 4: 200000, 5: 300000, 6: 400000, 7: 500000, 8: 650000}

def get_hub_bonus(n_lines):
    if n_lines in HUB_BONUS:
        return HUB_BONUS[n_lines]
    if n_lines > 8:
        return 650000 + (n_lines - 8) * 50000
    return 0

# First pass: compute local ridership
for s in all_stations:
    system = s['system']
    pt = s['geometry']

    # Check if inside Okami wards
    in_ward = False
    for wd in ward_list:
        if wd['geom'].contains(pt):
            in_ward = True
            s['ward'] = wd['name']
            break

    if in_ward:
        # Density-based catchment
        radius = CATCHMENT_RADIUS[system]
        buffer_geom = pt.buffer(radius / 111.0)
        catchment_pop = 0
        for wd in ward_list:
            if wd['geom'].intersects(buffer_geom):
                intersection = wd['geom'].intersection(buffer_geom)
                if wd['geom'].area > 0:
                    ratio = intersection.area / wd['geom'].area
                    catchment_pop += wd['pop'] * ratio
        s['catchment_pop'] = catchment_pop
        s['catchment_type'] = 'ward'
    else:
        # Municipality-based catchment
        density, area_name, area_type = get_density_and_area(pt)
        if density > 0:
            radius = CATCHMENT_RADIUS[system]
            catchment_area_km2 = math.pi * radius * radius
            s['catchment_pop'] = density * catchment_area_km2
            s['catchment_type'] = 'municipality'
        else:
            # Prefecture-based catchment (fallback)
            pref = s.get('prefecture', '')
            if pref and pref in pref_data:
                pref_pop = pref_data[pref]['pop']
                n_stations = max(pref_station_counts.get(pref, 1), 1)
                s['catchment_pop'] = pref_pop / n_stations
                s['catchment_type'] = 'prefecture'
            else:
                s['catchment_pop'] = 50000  # Default
                s['catchment_type'] = 'default'

    s['local_ridership'] = s['catchment_pop'] * USAGE_RATE[system]
    s['d_center_km'] = dist_km(pt, okami_chuo) if okami_chuo else 0

    # Get area name
    if not in_ward:
        _, area_name, _ = get_density_and_area(pt)
        s['ward'] = area_name

# Group stations by hub
hub_stations = defaultdict(list)
for i, s in enumerate(all_stations):
    hub_stations[s['hub_id']].append(i)

# Compute hub bonus share (proportional to local ridership)
hub_bonus_map = {}
for hid, indices in hub_stations.items():
    n_lines = len(hub_lines[hid])
    total_hub_bonus = get_hub_bonus(n_lines)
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

    # Shinkansen bonus — intercity passengers at shinkansen stations
    shinkansen_bonus = 0
    if s.get('shinkansen'):
        if n_lines >= 7:
            shinkansen_bonus = 175000  # Major hub: Tokyo Station level
        elif n_lines >= 4:
            shinkansen_bonus = 100000  # Medium hub
        elif n_lines >= 2:
            shinkansen_bonus = 50000   # Small shinkansen station
        else:
            shinkansen_bonus = 30000   #Minor stop

    d_center = s['d_center_km']
    if system == 'Metro' and d_center < 5:
        system_factor = 1.15
    elif system == 'OR' and 'Main' in s.get('line', ''):
        system_factor = 1.10
    else:
        system_factor = 1.0

    daily = (local_ridership + hub_bonus + shinkansen_bonus) * system_factor
    daily = max(300, min(800000, daily))

    ridership_results.append({
        'name': s['base'],
        'system': system,
        'n_lines': n_lines,
        'daily_ridership': int(daily),
        'local_ridership': int(local_ridership),
        'hub_bonus': hub_bonus,
        'shinkansen_bonus': shinkansen_bonus,
        'catchment_pop': int(s['catchment_pop']),
        'catchment_type': s.get('catchment_type', ''),
        'area_name': s.get('ward', '?'),
        'prefecture': s.get('prefecture', ''),
        'd_center_km': round(d_center, 2),
        'geometry': s['geometry']
    })

# ============================================================
# RESULTS
# ============================================================
ridership_results.sort(key=lambda x: -x['daily_ridership'])

print(f"\n=== TOP 40 STATIONS BY DAILY RIDERSHIP ===\n")
print(f"{'#':>3s} {'Station':<30s} {'Sys':>7s} {'Lines':>5s} {'Daily':>9s}  {'Local':>7s} {'Hub':>7s}  {'Area':<15s} {'Pref':<15s} {'Dist':>5s}")
print("-" * 120)

for rank, s in enumerate(ridership_results[:40], 1):
    print(f"{rank:>3d} {s['name']:<30s} {s['system']:>7s} {s['n_lines']:>5d} {s['daily_ridership']:>9,}  {s['local_ridership']:>7,} {s['hub_bonus']:>7,}  {s['area_name']:<15s} {s['prefecture']:<15s} {s['d_center_km']:>5.1f}km")

# System totals
print(f"\n=== SYSTEM TOTALS ===\n")
for system in ['Metro', 'OR', 'Private']:
    sys_stations = [s for s in ridership_results if s['system'] == system]
    total = sum(s['daily_ridership'] for s in sys_stations)
    avg = total / len(sys_stations) if sys_stations else 0
    hub_bonus_total = sum(s['hub_bonus'] for s in sys_stations)
    print(f"  {system:>7s}: {len(sys_stations):>4d} stations, {total:>10,} daily, {avg:>8,.0f} avg  ({hub_bonus_total:,} hub bonus)")

grand_total = sum(s['daily_ridership'] for s in ridership_results)
total_pop = sum(p['pop'] for p in pref_data.values())
print(f"\n  TOTAL: {len(ridership_results)} stations, {grand_total:,} daily ridership")
print(f"  Regional population: {total_pop:,}")
print(f"  Per capita: {grand_total/total_pop:.2f} trips/person/day")

# Ridership by prefecture
print(f"\n=== RIDERSHIP BY PREFECTURE ===\n")
print(f"{'Prefecture':<25s} {'Pop':>12s} {'St':>4s} {'Daily':>10s} {'Per cap':>8s}")
print("-" * 65)

pref_ridership = defaultdict(lambda: {'pop': 0, 'stations': 0, 'ridership': 0})
for s in ridership_results:
    pref = s['prefecture'] or 'Unknown'
    pref_ridership[pref]['stations'] += 1
    pref_ridership[pref]['ridership'] += s['daily_ridership']

for pname, pdata in pref_data.items():
    if pname in pref_ridership:
        pref_ridership[pname]['pop'] = pdata['pop']

for name in sorted(pref_ridership.keys(), key=lambda x: -pref_ridership[x]['ridership']):
    pr = pref_ridership[name]
    if pr['stations'] == 0: continue
    per_cap = pr['ridership'] / pr['pop'] if pr['pop'] > 0 else 0
    print(f"  {name:<25s} {pr['pop']:>12,} {pr['stations']:>4d} {pr['ridership']:>10,} {per_cap:>8.2f}")

# Save
print("\nSaving...")
ridership_gdf = gpd.GeoDataFrame(ridership_results, crs='EPSG:4326')
ridership_path = f'{base}\\Non OR Railways of Okaiken\\OKAMI_STATION_RIDERSHIP.gpkg'
ridership_gdf.to_file(ridership_path, driver='GPKG')
print(f"  Saved {len(ridership_gdf)} stations to {ridership_path}")
