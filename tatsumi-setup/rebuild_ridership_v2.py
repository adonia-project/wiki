import geopandas as gpd
import sys, math, re, sqlite3
from shapely.geometry import Point
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load all data
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')

# Find Okami Chuo for distance calculation
chuo_pt = None
for _, r in metro.iterrows():
    if 'Okami Chuo' in str(r.get('name_en', '')):
        chuo_pt = r.geometry
        break

def dk(p1, p2):
    dx = (p1.x - p2.x) * 106.5
    dy = (p1.y - p2.y) * 111.0
    return math.sqrt(dx*dx + dy*dy)

def base_name(n):
    return re.sub(r'\s*\([A-Z]{1,2}\)$', '', n).strip()

# ========================================
# PREFECTURE DATA
# ========================================
PREFECTURES = {
    'Okami Metropolis': {'pop': 29473802, 'city_pop': 8259189},
    'Yamagata Prefecture': {'pop': 1815109, 'density': 802.71},
    'Akita Prefecture': {'pop': 1975683, 'density': 200},
    'Yonezawa Prefecture': {'pop': 2090036, 'density': 917.39},
    'Fukushima Prefecture': {'pop': 1714099, 'density': 500},
    'Tokuyama Prefecture': {'pop': 1826990, 'density': 800},
    'Okazaki Prefecture': {'pop': 1770019, 'density': 432.23},
    'Iwate Prefecture': {'pop': 800000, 'density': 150},
    'Hirogawa Prefecture': {'pop': 200000, 'density': 200},
}

#airport passenger data
AIRPORTS = {
    'Okami-Tobu Airport': {
        'annual_passengers': 45217832,
        'rail_share': 0.40,
        'stations': {
            ('Metro', 'I', 1): 0.35,  # Terminal 1 - Metro
            ('Metro', 'I', 2): 0.25,  # Terminal 2 - Metro
            ('OR', 'OR Okami-Tobu Line', 3): 0.25,  # OR
            # Private Santetsu not in data, skip
        }
    },
    'Tokuyama Hirao Airport': {
        'annual_passengers': 92000000,
        'rail_share': 0.40,
        'stations': {
            ('OR', 'OR Tokuyama Hirao Airport Line', 1): 0.70,  # OR gets most
            ('Private', 'Tokuden Airport Express Line', 1): 0.30,  # Tokuden express
        }
    },
}

# ========================================
# MODEL PARAMETERS
# ========================================
RADII = {'Metro': 0.8, 'Private': 1.5, 'OR': 1.5}
CAPTURE = {'Metro': 0.40, 'Private': 0.20, 'OR': 0.25}
HUB_BONUS = {1: 0, 2: 15000, 3: 35000, 4: 60000}

def get_hub_bonus(n):
    if n >= 4: return 60000
    return HUB_BONUS.get(n, 60000)

# ========================================
# COLLECT ALL STATIONS
# ========================================
all_stations = []

for _, r in metro.iterrows():
    all_stations.append({
        'name': str(r['name_en']).strip(),
        'base': base_name(str(r['name_en'])),
        'line': str(r['line_code']).strip(),
        'seq': r['sequence'],
        'system': 'Metro',
        'geom': r.geometry,
        'prefecture': '',
        'municipality': 'Okami',
    })

for _, r in priv.iterrows():
    all_stations.append({
        'name': str(r['name_en']).strip(),
        'base': base_name(str(r['name_en'])),
        'line': str(r.get('line_name', r.get('line_code', ''))).strip(),
        'seq': r.get('sequence', 0),
        'system': 'Private',
        'geom': r.geometry,
        'prefecture': '',
        'municipality': 'Okami',
    })

for _, r in or_s.iterrows():
    all_stations.append({
        'name': str(r['name_en']).strip(),
        'base': base_name(str(r['name_en'])),
        'line': str(r['line_name']).strip(),
        'seq': r['sequence'],
        'system': 'OR',
        'geom': r.geometry,
        'prefecture': str(r.get('prefecture', '')).strip(),
        'municipality': str(r.get('municipality', '')).strip(),
    })

print(f"Total stations: {len(all_stations)}")
print(f"  Metro: {sum(1 for s in all_stations if s['system']=='Metro')}")
print(f"  Private: {sum(1 for s in all_stations if s['system']=='Private')}")
print(f"  OR: {sum(1 for s in all_stations if s['system']=='OR')}")

# ========================================
# STEP 1: Compute catchment_pop
# ========================================
print("\nComputing catchment populations...")

# Pre-compute ward data
ward_data = []
for _, w in wards.iterrows():
    ward_data.append({
        'name': w['ward'],
        'pop': w['population'],
        'density': w['density_per_km2'],
        'geom': w.geometry,
        'area': w.geometry.area
    })

# Count OR stations per prefecture (for non-ward catchment)
pref_station_counts = defaultdict(int)
for st in all_stations:
    if st['system'] in ('OR', 'Private') and st['prefecture'] and st['prefecture'] != 'Okami Metropolis':
        pref_station_counts[st['prefecture']] += 1

# For Okami Metropolis outside city: 53 OR stations + some Private
# Non-city metropolis pop = 29,473,802 - 8,259,189 = 21,214,613
# Count stations in Okami Metropolis but outside Okami municipality
metro_outside_count = 0
for st in all_stations:
    if st['prefecture'] == 'Okami Metropolis' and st['municipality'] != 'Okami':
        metro_outside_count += 1

pref_station_counts['Okami Metropolis (outside city)'] = metro_outside_count

print(f"  Prefecture station counts: {dict(pref_station_counts)}")

# For Private stations: check if they're inside wards
# Private GeoPackage doesn't have prefecture data, so check by geometry
for st in all_stations:
    if st['system'] == 'Private':
        # Check if inside any ward
        in_ward = False
        for wd in ward_data:
            if wd['geom'].contains(st['geom']):
                in_ward = True
                st['municipality'] = 'Okami'
                break
        if not in_ward:
            st['municipality'] = 'Outside Okami'
            # Try to determine prefecture from nearest OR station
            # For now, mark as unknown

# Compute catchment for each station
for i, st in enumerate(all_stations):
    # Check if this is an airport station
    is_airport = False
    for airport_name, airport_data in AIRPORTS.items():
        for (sys_name, line_name, seq), share in airport_data['stations'].items():
            if st['system'] == sys_name and st['line'] == line_name and st['seq'] == seq:
                daily_airport = airport_data['annual_passengers'] / 365 * airport_data['rail_share'] * share
                st['catchment_pop'] = 0  # Override later
                st['is_airport'] = True
                st['airport_ridership'] = daily_airport
                is_airport = True
                break
        if is_airport:
            break
    
    if is_airport:
        continue
    
    st['is_airport'] = False
    st['airport_ridership'] = 0
    
    # Check if inside Okami wards
    in_ward = False
    for wd in ward_data:
        if wd['geom'].contains(st['geom']):
            in_ward = True
            st['ward'] = wd['name']
            break
    
    if in_ward:
        # Use ward-based buffer catchment (same as before)
        radius_km = RADII[st['system']]
        buffer_deg = radius_km / 111.0
        buffer = st['geom'].buffer(buffer_deg)
        
        catchment_pop = 0
        for wd in ward_data:
            if wd['geom'].intersects(buffer):
                intersection = wd['geom'].intersection(buffer)
                if wd['area'] > 0:
                    ratio = intersection.area / wd['area']
                    catchment_pop += wd['pop'] * ratio
        
        st['catchment_pop'] = catchment_pop
        st['ward'] = st.get('ward', '?')
    else:
        # Outside Okami wards - use prefecture-based catchment
        pref = st.get('prefecture', '')
        muni = st.get('municipality', '')
        
        if pref and pref in PREFECTURES:
            pref_data = PREFECTURES[pref]
            pref_pop = pref_data['pop']
            
            if pref == 'Okami Metropolis' and muni == 'Okami':
                # This shouldn't happen (already checked wards), but just in case
                pref_pop = PREFECTURES['Okami Metropolis']['city_pop']
            
            if pref == 'Okami Metropolis' and muni != 'Okami':
                # Outside city but in metropolis
                pref_pop = PREFECTURES['Okami Metropolis']['pop'] - PREFECTURES['Okami Metropolis']['city_pop']
                count_key = 'Okami Metropolis (outside city)'
            else:
                count_key = pref
            
            n_stations = pref_station_counts.get(count_key, 1)
            st['catchment_pop'] = pref_pop / n_stations
        else:
            # Unknown prefecture - use a default
            st['catchment_pop'] = 50000  # Default catchment
        
        st['ward'] = pref if pref else '?'
    
    st['d_center_km'] = dk(st['geom'], chuo_pt) if chuo_pt else 0

# Set d_center for airport stations too
for st in all_stations:
    if st.get('is_airport'):
        st['d_center_km'] = dk(st['geom'], chuo_pt) if chuo_pt else 0

print("  Done.")

# ========================================
# STEP 2: Group into hubs
# ========================================
print("Grouping hubs...")
hub_id = [0] * len(all_stations)
for i in range(len(all_stations)):
    if hub_id[i] > 0:
        continue
    hub_id[i] = i + 1
    for j in range(i+1, len(all_stations)):
        if hub_id[j] > 0:
            continue
        d = dk(all_stations[i]['geom'], all_stations[j]['geom'])
        if d < 0.1:
            hub_id[j] = i + 1

hub_lines = defaultdict(set)
for i, st in enumerate(all_stations):
    hub_lines[hub_id[i]].add((st['system'], st['line']))

for i, st in enumerate(all_stations):
    st['n_lines'] = len(hub_lines[hub_id[i]])

# ========================================
# STEP 3: Compute ridership
# ========================================
print("Computing ridership...")
for st in all_stations:
    if st.get('is_airport'):
        st['local_ridership'] = st['airport_ridership']
        st['hub_bonus'] = get_hub_bonus(st['n_lines'])
        st['daily_ridership'] = st['local_ridership'] + st['hub_bonus']
    else:
        st['local_ridership'] = st['catchment_pop'] * CAPTURE[st['system']]
        st['hub_bonus'] = get_hub_bonus(st['n_lines'])
        st['daily_ridership'] = st['local_ridership'] + st['hub_bonus']

# ========================================
# STEP 4: Report pre-calibration
# ========================================
print("\n=== RIDERSHIP MODEL (PRE-CALIBRATION) ===")
total_metro = sum(s['daily_ridership'] for s in all_stations if s['system']=='Metro')
total_priv = sum(s['daily_ridership'] for s in all_stations if s['system']=='Private')
total_or = sum(s['daily_ridership'] for s in all_stations if s['system']=='OR')
print(f"  Metro:    {total_metro:>12,.0f}  (wiki: 4,980,000)")
print(f"  Private:  {total_priv:>12,.0f}")
print(f"  OR:       {total_or:>12,.0f}")
print(f"  Total:    {total_metro+total_priv+total_or:>12,.0f}")

# Airport ridership
print("\n=== AIRPORT STATIONS ===")
for st in all_stations:
    if st.get('is_airport'):
        print(f"  {st['name']:<35s} {st['system']:<8s} daily={st['daily_ridership']:>8,.0f}  (airport-derived)")

# ========================================
# STEP 5: Calibrate Metro to 4.98M
# ========================================
if total_metro > 0:
    metro_scale = 4980000 / total_metro
    print(f"\n  Metro scale factor: {metro_scale:.4f}")
    for st in all_stations:
        if st['system'] == 'Metro':
            st['daily_ridership'] = st['daily_ridership'] * metro_scale

total_metro2 = sum(s['daily_ridership'] for s in all_stations if s['system']=='Metro')
print(f"\n=== AFTER CALIBRATION ===")
print(f"  Metro:    {total_metro2:>12,.0f}  (target: 4,980,000)")
print(f"  Private:  {total_priv:>12,.0f}")
print(f"  OR:       {total_or:>12,.0f}")
print(f"  Total:    {total_metro2+total_priv+total_or:>12,.0f}")

# Top 10
print("\n=== TOP 10 STATIONS ===")
sorted_st = sorted(all_stations, key=lambda x: x['daily_ridership'], reverse=True)
for s in sorted_st[:10]:
    print(f"  {s['name']:<35s} {s['system']:<8s} daily={s['daily_ridership']:>8,.0f} n={s['n_lines']}")

# Bottom 5
print("\n=== BOTTOM 5 STATIONS ===")
for s in sorted_st[-5:]:
    print(f"  {s['name']:<35s} {s['system']:<8s} daily={s['daily_ridership']:>8,.0f} n={s['n_lines']}")

# OR stations with 0 ridership
zero_or = [s for s in all_stations if s['system'] == 'OR' and s['daily_ridership'] < 100]
print(f"\n=== OR STATIONS WITH <100 DAILY RIDERSHIP: {len(zero_or)} ===")
for s in zero_or[:10]:
    print(f"  {s['name']:<25s} line={s['line']:<30s} pref={s.get('prefecture','')}  catch={s.get('catchment_pop',0):,.0f}")

# ========================================
# STEP 6: Save
# ========================================
print("\nSaving...")
out_rows = []
for st in all_stations:
    out_rows.append({
        'name': st['base'],
        'system': st['system'],
        'n_lines': st['n_lines'],
        'daily_ridership': round(st['daily_ridership']),
        'local_ridership': round(st['local_ridership']),
        'hub_bonus': st['hub_bonus'],
        'catchment_pop': round(st.get('catchment_pop', 0)),
        'area_name': st.get('ward', '?'),
        'd_center_km': round(st['d_center_km'], 2),
        'geometry': st['geom']
    })

out_gdf = gpd.GeoDataFrame(out_rows, geometry='geometry', crs='EPSG:4326')
out_path = base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg'
out_gdf.to_file(out_path, driver='GPKG')
print(f"  Saved {len(out_gdf)} rows to {out_path}")
print("  Done.")
