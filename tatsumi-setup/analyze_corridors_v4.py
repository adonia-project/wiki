import geopandas as gpd
import sys, math
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

r = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')
or_lines = gpd.read_file(base + r'\OR Railways\Okami City Netwrok.gpkg')
priv_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')

line_geoms = {}
for _, row in or_lines.iterrows():
    line_geoms[str(row.get('Line Name', '')).strip()] = row.geometry
for _, row in priv_lines.iterrows():
    line_geoms[str(row.get('line_name', '')).strip()] = row.geometry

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

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Find Chuo
chuo = or_s[or_s['name_en'] == 'Okami Chuo']
chuo_pt = chuo.iloc[0].geometry

# ============================================================
# For OR: project stations onto line geometry to get correct
# order and distance. For Private: project stations onto their
# line geometry to find the segment from Okami to destination.
# ============================================================

def project_station_onto_line(station_pt, line_geom):
    """Get distance along line from start to the nearest point to station."""
    # Use shapely's project method
    d = line_geom.project(station_pt)
    # Convert to km
    # We need to measure the line geometry in km, not degrees
    # Use a sampling approach: measure along the line
    return d

def line_length_up_to(geom, distance):
    """Length of line geometry from start to a given degree-distance."""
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
            # Interpolate
            remaining = distance - total_deg
            if seg_deg > 0:
                frac = remaining / seg_deg
                total_km += seg_km * frac
            return total_km
        
        total_deg += seg_deg
        total_km += seg_km
    
    return total_km

def get_or_route_km(line_name, dest_name):
    """Get OR route distance from Chuo to destination along line geometry."""
    geom = line_geoms.get(line_name)
    if not geom:
        return None, None
    
    # Find Chuo and destination on this line
    chuo_match = or_s[(or_s['name_en'] == 'Okami Chuo') & (or_s['line_name'] == line_name)]
    dest_match = or_s[(or_s['name_en'] == dest_name) & (or_s['line_name'] == line_name)]
    
    if len(chuo_match) == 0:
        # Chuo not on this line — find nearest point on line to Chuo
        chuo_proj = geom.project(chuo_pt)
        chuo_km = line_length_up_to(geom, chuo_proj)
    else:
        chuo_proj = geom.project(chuo_match.iloc[0].geometry)
        chuo_km = line_length_up_to(geom, chuo_proj)
    
    if len(dest_match) == 0:
        return None, None
    
    dest_proj = geom.project(dest_match.iloc[0].geometry)
    dest_km = line_length_up_to(geom, dest_proj)
    
    route_km = abs(dest_km - chuo_km)
    return route_km, chuo_km

def get_priv_route_km(line_name, start_name, dest_name):
    """Get Private route distance from start station to destination along line geometry."""
    geom = line_geoms.get(line_name)
    if not geom:
        return None, None
    
    start_match = priv[(priv['name_en'] == start_name) & (priv['line_name'] == line_name)]
    dest_match = priv[(priv['name_en'] == dest_name) & (priv['line_name'] == line_name)]
    
    # Also check OR stations (for shared hubs like Otemachi)
    if len(start_match) == 0:
        start_match = or_s[(or_s['name_en'] == start_name)]
        if len(start_match) > 0:
            start_pt = start_match.iloc[0].geometry
        else:
            return None, None
    else:
        start_pt = start_match.iloc[0].geometry
    
    if len(dest_match) == 0:
        # Try OR stations
        dest_match = or_s[(or_s['name_en'] == dest_name)]
        if len(dest_match) > 0:
            dest_pt = dest_match.iloc[0].geometry
        else:
            return None, None
    else:
        dest_pt = dest_match.iloc[0].geometry
    
    start_proj = geom.project(start_pt)
    dest_proj = geom.project(dest_pt)
    
    start_km = line_length_up_to(geom, start_proj)
    dest_km = line_length_up_to(geom, dest_proj)
    
    route_km = abs(dest_km - start_km)
    return route_km, start_km

# ============================================================
# CORRIDORS
# ============================================================

corridors = [
    {
        'name': 'Okami → Akita',
        'or_line': 'OR Main Line',
        'or_dest': 'Akita',
        'or_speed': 130,
        'priv': [
            ('Akitetsu Akita Line', 'Otemachi', 'Akitashi', 110),
        ],
        'note': 'Akitetsu tunnels directly NW through mountain. OR goes N through Yonezawa.',
    },
    {
        'name': 'Okami → Yamagata',
        'or_line': 'OR Yamagata Line',
        'or_dest': 'Hon-Yamagata',
        'or_speed': 120,
        'priv': [
            ('Yometsu Main Line', 'Otemachi', 'Hon-Yamagata', 110),
        ],
        'note': 'Yometsu serves Otemachi (5-line hub) and 34 stations. OR Yamagata is only 7 stations.',
    },
    {
        'name': 'Okami → Fukushima City',
        'or_line': 'OR Fukushima Line',
        'or_dest': 'Fukushima',
        'or_speed': 130,
        'priv': [
            ('Fukukyu Fukushima Line', 'Okami Chuo', 'Fukushima', 110),
            ('Fukukyu Tomioka Line', 'Kawanishi', 'Tomioka', 100),
        ],
        'note': 'Fukukyu starts at Okami Chuo. OR Fukushima Line is a separate route.',
    },
    {
        'name': 'Okami → Yonezawa',
        'or_line': 'OR Main Line',
        'or_dest': 'Yonezawa',
        'or_speed': 130,
        'priv': [
            ('Yometsu Main Line', 'Otemachi', 'Yonezawa', 110),
        ],
        'note': 'OR goes N on Main Line. Yometsu goes through Otemachi and Kasuganohara.',
    },
    {
        'name': 'Okami → Okazaki',
        'or_line': 'OR Okazaki Line',
        'or_dest': 'Okazaki',
        'or_speed': 130,
        'priv': [
            ('Okaden Okazaki Line', 'Mito', 'Okazaki', 100),
            ('Okaden Toyohama Line', 'Tama Center', 'Rintani', 100),
        ],
        'note': 'Okaden serves Tama Center (3 lines, 90K). OR Okazaki is a branch line.',
    },
    {
        'name': 'Okami → Tokuyama',
        'or_line': 'OR Main Line',
        'or_dest': 'Tokuyama',
        'or_speed': 130,
        'priv': [
            ('Toukai Main Line', 'Tamade', 'Tachikawa', 110),
            ('Tokuden Main Line', 'Tamade', 'Sumireba', 100),
            ('Tokuden Sakae Line', 'Sakaemachi', 'Tokudennagashima', 100),
        ],
        'note': 'Toukai+Tokuden form a parallel corridor through Tama ward.',
    },
]

print("=" * 80)
print("INTERCITY CORRIDOR COMPETITION (line geometry-based)")
print("=" * 80)

for c in corridors:
    print(f"\n{'─'*80}")
    print(f"  {c['name']}")
    print(f"  {c['note']}")
    print(f"{'─'*80}")
    
    # --- OR side ---
    or_route_km, chuo_km = get_or_route_km(c['or_line'], c['or_dest'])
    or_time = or_route_km / c['or_speed'] * 60 if or_route_km else 0
    
    # OR ridership (stations on this line between Chuo and destination)
    or_line_stations = or_s[or_s['line_name'] == c['or_line']]
    or_names = or_line_stations['name_en'].tolist()
    or_r = r[(r['system'] == 'OR') & (r['name'].isin(or_names))]
    or_ridership = or_r['daily_ridership'].sum() if len(or_r) > 0 else 0
    or_station_count = len(or_line_stations)
    
    print(f"\n  OR: {c['or_line']}")
    print(f"    Route: {or_route_km:.1f} km from Chuo to {c['or_dest']}")
    print(f"    Stations: {or_station_count}")
    print(f"    Express time: {or_time:.1f} min @ {c['or_speed']} km/h")
    print(f"    Ridership: {or_ridership:,} daily")
    
    # --- Private side ---
    priv_total_km = 0
    priv_total_time = 0
    priv_total_stations = 0
    priv_total_ridership = 0
    priv_details = []
    
    for priv_line_name, start_name, dest_name, priv_speed in c['priv']:
        priv_route_km, start_km = get_priv_route_km(priv_line_name, start_name, dest_name)
        if priv_route_km is None:
            # Fall back to full line length
            geom = line_geoms.get(priv_line_name)
            priv_route_km = line_length_km(geom) if geom else 0
        
        priv_time = priv_route_km / priv_speed * 60
        priv_stations = priv[priv['line_name'] == priv_line_name]
        priv_names = priv_stations['name_en'].tolist()
        priv_r = r[(r['system'] == 'Private') & (r['name'].isin(priv_names))]
        priv_ridership = priv_r['daily_ridership'].sum() if len(priv_r) > 0 else 0
        
        priv_total_km += priv_route_km
        priv_total_time += priv_time
        priv_total_stations += len(priv_stations)
        priv_total_ridership += priv_ridership
        
        priv_details.append({
            'name': priv_line_name, 'route_km': priv_route_km, 'time': priv_time,
            'stations': len(priv_stations), 'ridership': priv_ridership, 'speed': priv_speed
        })
        
        print(f"\n  Private: {priv_line_name}")
        print(f"    Route: {priv_route_km:.1f} km from {start_name} to {dest_name}")
        print(f"    Stations: {len(priv_stations)}")
        print(f"    Express time: {priv_time:.1f} min @ {priv_speed} km/h")
        print(f"    Ridership: {priv_ridership:,} daily")
    
    # Use the best (shortest) private route for comparison
    best_priv = min(priv_details, key=lambda x: x['time']) if priv_details else None
    
    # --- Comparison ---
    ratio = priv_total_ridership / or_ridership if or_ridership > 0 else 0
    time_diff = or_time - best_priv['time'] if best_priv else 0
    km_diff = or_route_km - best_priv['route_km'] if best_priv else 0
    
    print(f"\n  --- Comparison ---")
    print(f"  {'':>20s} {'OR':>12s}  {'Private (best)':>15s}")
    print(f"  {'-'*55}")
    if best_priv:
        print(f"  {'Route length':>20s} {or_route_km:>10.1f} km  {best_priv['route_km']:>13.1f} km")
        print(f"  {'Express time':>20s} {or_time:>10.1f} min  {best_priv['time']:>13.1f} min")
        print(f"  {'Time difference':>20s} {'':>12s}  {time_diff:>+13.1f} min {'(Private faster)' if time_diff < 0 else '(OR faster)'}")
        print(f"  {'Distance difference':>20s} {'':>12s}  {km_diff:>+13.1f} km")
    print(f"  {'Stations':>20s} {or_station_count:>12d}  {priv_total_stations:>15d}")
    print(f"  {'Ridership':>20s} {or_ridership:>12,}  {priv_total_ridership:>15,}")
    print(f"  {'Priv/OR ratio':>20s} {'':>12s}  {ratio:>14.2f}x")
    
    if ratio > 0.8: verdict = "NECK AND NECK"
    elif ratio > 0.5: verdict = "OR LEADS"
    elif ratio > 0.25: verdict = "OR DOMINATES"
    else: verdict = "OR OVERWHELMING"
    
    if time_diff > 0:
        verdict += f" — but Private is {abs(time_diff):.0f} min FASTER"
    print(f"  {'Verdict':>20s} {verdict}")

# ============================================================
# SUMMARY
# ============================================================
print(f"\n{'='*80}")
print("SUMMARY")
print("=" * 80)

print(f"\n  {'Corridor':<25s} {'OR km':>7s} {'Priv km':>8s} {'OR min':>7s} {'Priv min':>8s} {'Faster':>8s} {'Ratio':>6s}")
print(f"  {'-'*75}")

for c in corridors:
    or_route_km, _ = get_or_route_km(c['or_line'], c['or_dest'])
    or_time = or_route_km / c['or_speed'] * 60 if or_route_km else 0
    
    or_line_stations = or_s[or_s['line_name'] == c['or_line']]
    or_names = or_line_stations['name_en'].tolist()
    or_r = r[(r['system'] == 'OR') & (r['name'].isin(or_names))]
    or_ridership = or_r['daily_ridership'].sum() if len(or_r) > 0 else 0
    
    best_priv_time = 999
    best_priv_km = 0
    priv_total_ridership = 0
    
    for priv_line_name, start_name, dest_name, priv_speed in c['priv']:
        priv_route_km, _ = get_priv_route_km(priv_line_name, start_name, dest_name)
        if priv_route_km is None:
            geom = line_geoms.get(priv_line_name)
            priv_route_km = line_length_km(geom) if geom else 0
        priv_time = priv_route_km / priv_speed * 60
        if priv_time < best_priv_time:
            best_priv_time = priv_time
            best_priv_km = priv_route_km
        
        priv_stations = priv[priv['line_name'] == priv_line_name]
        priv_names = priv_stations['name_en'].tolist()
        priv_r = r[(r['system'] == 'Private') & (r['name'].isin(priv_names))]
        priv_total_ridership += priv_r['daily_ridership'].sum() if len(priv_r) > 0 else 0
    
    ratio = priv_total_ridership / or_ridership if or_ridership > 0 else 0
    faster = "Private" if best_priv_time < or_time else "OR"
    print(f"  {c['name']:<25s} {or_route_km:>6.1f}km {best_priv_km:>7.1f}km {or_time:>6.1f}m {best_priv_time:>7.1f}m {faster:>8s} {ratio:>5.2f}x")
