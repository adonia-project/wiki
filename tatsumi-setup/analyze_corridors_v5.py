import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

r = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')
or_lines = gpd.read_file(base + r'\OR Railways\Okami City Netwrok.gpkg')
priv_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')

def line_length_km(geom):
    if geom.geom_type == 'LineString':
        total = 0
        coords = list(geom.coords)
        for i in range(1, len(coords)):
            dx = (coords[i][0] - coords[i-1][0]) * 106.5
            dy = (coords[i][1] - coords[i-1][1]) * 111.0
            total += math.sqrt(dx**2 + dy**2)
        return total
    elif geom.geom_type == 'MultiLineString':
        return sum(line_length_km(g) for g in geom.geoms)
    return 0

# Build line_geoms — keep the LONGEST geometry for duplicate names
line_geoms = {}
for _, row in or_lines.iterrows():
    name = str(row.get('Line Name', '')).strip()
    length = line_length_km(row.geometry)
    if name not in line_geoms or length > line_length_km(line_geoms[name]):
        line_geoms[name] = row.geometry
for _, row in priv_lines.iterrows():
    name = str(row.get('line_name', '')).strip()
    length = line_length_km(row.geometry)
    if name not in line_geoms or length > line_length_km(line_geoms[name]):
        line_geoms[name] = row.geometry

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

chuo = or_s[or_s['name_en'] == 'Okami Chuo']
chuo_pt = chuo.iloc[0].geometry

def line_length_up_to(geom, distance):
    """Length of line geometry from start to a given degree-distance along line."""
    if geom.geom_type == 'LineString':
        coords = list(geom.coords)
    elif geom.geom_type == 'MultiLineString':
        coords = []
        for g in geom.geoms:
            coords.extend(list(g.coords))
    else:
        return 0
    total_deg = 0
    total_km = 0
    for i in range(1, len(coords)):
        dx = (coords[i][0] - coords[i-1][0])
        dy = (coords[i][1] - coords[i-1][1])
        seg_deg = math.sqrt(dx**2 + dy**2)
        seg_km = math.sqrt((dx*106.5)**2 + (dy*111.0)**2)
        if total_deg + seg_deg >= distance:
            remaining = distance - total_deg
            if seg_deg > 0:
                total_km += seg_km * (remaining / seg_deg)
            return total_km
        total_deg += seg_deg
        total_km += seg_km
    return total_km

def or_route_km(line_name, dest_name):
    """OR route distance from Chuo to destination along line geometry."""
    geom = line_geoms.get(line_name)
    if not geom: return None
    # Find Chuo on this line
    chuo_match = or_s[(or_s['name_en'] == 'Okami Chuo') & (or_s['line_name'] == line_name)]
    dest_match = or_s[(or_s['name_en'] == dest_name) & (or_s['line_name'] == line_name)]
    if len(dest_match) == 0: return None
    if len(chuo_match) > 0:
        chuo_proj = geom.project(chuo_match.iloc[0].geometry)
    else:
        chuo_proj = geom.project(chuo_pt)
    dest_proj = geom.project(dest_match.iloc[0].geometry)
    chuo_km = line_length_up_to(geom, chuo_proj)
    dest_km = line_length_up_to(geom, dest_proj)
    return abs(dest_km - chuo_km)

def priv_route_km(line_name, start_name, dest_name):
    """Private route distance from start to destination along line geometry."""
    geom = line_geoms.get(line_name)
    if not geom: return None
    # Find start and dest on this private line
    start_match = priv[(priv['name_en'] == start_name) & (priv['line_name'] == line_name)]
    dest_match = priv[(priv['name_en'] == dest_name) & (priv['line_name'] == line_name)]
    if len(start_match) == 0 or len(dest_match) == 0: return None
    start_proj = geom.project(start_match.iloc[0].geometry)
    dest_proj = geom.project(dest_match.iloc[0].geometry)
    start_km = line_length_up_to(geom, start_proj)
    dest_km = line_length_up_to(geom, dest_proj)
    return abs(dest_km - start_km)

# ============================================================
# CORRECTED CORRIDORS
# ============================================================
corridors = [
    {
        'name': 'Okami → Akita',
        'or_line': 'OR Main Line', 'or_dest': 'Akita', 'or_speed': 130,
        'priv': [('Akitetsu Akita Line', 'Otemachi', 'Akitashi', 110)],
        'note': 'Akitetsu tunnels NW through mountain. OR goes N through Yonezawa.',
    },
    {
        'name': 'Okami → Yamagata',
        'or_line': 'OR Yamagata Line', 'or_dest': 'Hon-Yamagata', 'or_speed': 120,
        'priv': [('Yometsu Main Line', 'Otemachi', 'Yonezawa', 110),
                 ('Sanshi Mikami Line', 'Hon-Yamagata', 'Mikame', 100)],
        'note': 'Yometsu goes to Yonezawa (not Yamagata). Sanshi Mikami serves Yamagata-Iyo. OR Yamagata is direct.',
    },
    {
        'name': 'Okami → Fukushima City',
        'or_line': 'OR Fukushima Line', 'or_dest': 'Fukushima', 'or_speed': 130,
        'priv': [('Fukukyu Fukushima Line', 'Okami Chuo', 'Fukushimashi', 110)],
        'note': 'Fukukyu starts at Okami Chuo. OR Fukushima Line is a separate route.',
    },
    {
        'name': 'Okami → Yonezawa',
        'or_line': 'OR Main Line', 'or_dest': 'Yonezawa', 'or_speed': 130,
        'priv': [('Yometsu Main Line', 'Otemachi', 'Yonezawa', 110)],
        'note': 'OR goes N on Main Line. Yometsu goes through Otemachi and Kasuganohara.',
    },
    {
        'name': 'Okami → Okazaki',
        'or_line': 'OR Okazaki Line', 'or_dest': 'Okazaki', 'or_speed': 130,
        'priv': [('Okaden Okazaki Line', 'Okaden Rifu', 'Okazaki', 100)],
        'note': 'OR Okazaki Line is 125.5 km. Okaden serves Tama Center via Toyohama Line.',
    },
    {
        'name': 'Okami → Tokuyama',
        'or_line': 'OR Main Line', 'or_dest': 'Tokuyama', 'or_speed': 130,
        'priv': [('Toukai Main Line', 'Tamade', 'Tachikawa', 110),
                 ('Tokuden Main Line', 'Tamade', 'Tokuyamashi', 100)],
        'note': 'Toukai+Tokuden form a parallel corridor through Tama ward.',
    },
]

print("=" * 80)
print("INTERCITY CORRIDOR COMPETITION (line geometry, corrected)")
print("=" * 80)

for c in corridors:
    print(f"\n{'─'*80}")
    print(f"  {c['name']}")
    print(f"  {c['note']}")
    print(f"{'─'*80}")
    
    # OR
    or_km = or_route_km(c['or_line'], c['or_dest'])
    or_time = or_km / c['or_speed'] * 60 if or_km else 0
    or_stations = or_s[or_s['line_name'] == c['or_line']]
    or_names = or_stations['name_en'].tolist()
    or_r = r[(r['system'] == 'OR') & (r['name'].isin(or_names))]
    or_ridership = or_r['daily_ridership'].sum() if len(or_r) > 0 else 0
    
    print(f"\n  OR: {c['or_line']}")
    print(f"    Route: {or_km:.1f} km, {len(or_stations)} stations, {or_time:.1f} min @ {c['or_speed']} km/h")
    print(f"    Ridership: {or_ridership:,} daily")
    
    # Private
    best_time = 9999
    best_name = ""
    best_km = 0
    priv_total_ridership = 0
    priv_total_stations = 0
    
    for pline, pstart, pdest, pspeed in c['priv']:
        pkm = priv_route_km(pline, pstart, pdest)
        if pkm is None:
            geom = line_geoms.get(pline)
            pkm = line_length_km(geom) if geom else 0
        ptime = pkm / pspeed * 60
        pstations = priv[priv['line_name'] == pline]
        pnames = pstations['name_en'].tolist()
        pr = r[(r['system'] == 'Private') & (r['name'].isin(pnames))]
        pridership = pr['daily_ridership'].sum() if len(pr) > 0 else 0
        priv_total_ridership += pridership
        priv_total_stations += len(pstations)
        
        print(f"\n  Private: {pline}")
        print(f"    Route: {pkm:.1f} km ({pstart} → {pdest}), {len(pstations)} stations, {ptime:.1f} min @ {pspeed} km/h")
        print(f"    Ridership: {pridership:,} daily")
        
        if ptime < best_time:
            best_time = ptime
            best_name = pline
            best_km = pkm
    
    # Comparison
    ratio = priv_total_ridership / or_ridership if or_ridership > 0 else 0
    time_diff = best_time - or_time
    km_diff = best_km - or_km
    faster = "Private" if best_time < or_time else "OR"
    
    print(f"\n  --- Comparison ---")
    print(f"    {'OR':>20s}: {or_km:.1f} km, {or_time:.1f} min, {or_ridership:,} daily")
    print(f"    {'Private (fastest)':>20s}: {best_km:.1f} km, {best_time:.1f} min, {priv_total_ridership:,} daily")
    print(f"    {'Difference':>20s}: {km_diff:+.1f} km, {time_diff:+.1f} min ({faster} faster)")
    print(f"    {'Private/OR ratio':>20s}: {ratio:.2f}x (ridership)")

# ============================================================
# SUMMARY
# ============================================================
print(f"\n{'='*80}")
print("SUMMARY")
print("=" * 80)

print(f"\n  {'Corridor':<25s} {'OR km':>7s} {'Priv km':>8s} {'OR min':>7s} {'Priv min':>8s} {'Faster':>8s} {'RouteΔ':>8s} {'TimeΔ':>7s}")
print(f"  {'-'*80}")

for c in corridors:
    or_km = or_route_km(c['or_line'], c['or_dest'])
    or_time = or_km / c['or_speed'] * 60 if or_km else 0
    or_stations = or_s[or_s['line_name'] == c['or_line']]
    or_names = or_stations['name_en'].tolist()
    or_r = r[(r['system'] == 'OR') & (r['name'].isin(or_names))]
    or_ridership = or_r['daily_ridership'].sum() if len(or_r) > 0 else 0
    
    best_time = 9999; best_km = 0; priv_total_ridership = 0
    for pline, pstart, pdest, pspeed in c['priv']:
        pkm = priv_route_km(pline, pstart, pdest)
        if pkm is None:
            geom = line_geoms.get(pline)
            pkm = line_length_km(geom) if geom else 0
        ptime = pkm / pspeed * 60
        if ptime < best_time:
            best_time = ptime; best_km = pkm
        pstations = priv[priv['line_name'] == pline]
        pnames = pstations['name_en'].tolist()
        pr = r[(r['system'] == 'Private') & (r['name'].isin(pnames))]
        priv_total_ridership += pr['daily_ridership'].sum() if len(pr) > 0 else 0
    
    ratio = priv_total_ridership / or_ridership if or_ridership > 0 else 0
    faster = "Private" if best_time < or_time else "OR"
    km_diff = best_km - or_km
    time_diff = best_time - or_time
    print(f"  {c['name']:<25s} {or_km:>6.1f}km {best_km:>7.1f}km {or_time:>6.1f}m {best_time:>7.1f}m {faster:>8s} {km_diff:>+7.1f}km {time_diff:>+6.1f}m")

print(f"""
  The Akita corridor is the key rivalry:
  • Akitetsu tunnels directly NW through the mountain (84.5 km)
  • OR Main Line goes N through Yonezawa first (110.9 km)
  • Akitetsu is 26 km shorter and 5 min faster despite lower speed
  • This is the private railway's tunnel advantage — direct route vs OR's roundabout path
""")
