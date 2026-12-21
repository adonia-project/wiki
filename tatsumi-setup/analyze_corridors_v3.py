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

# ============================================================
# Project stations onto line geometry to get correct ordering
# ============================================================
def project_stations(line_geom, stations_gdf, line_name):
    """Project each station onto the line geometry, return sorted by position along line."""
    results = []
    for _, s in stations_gdf.iterrows():
        pt = s.geometry
        # Distance along the line
        try:
            pos = line_geom.project(pt)  # distance along line in degrees
            pos_km = line_length_km(LineString(list(line_geom.coords)[:int(pos*1000)+2] if line_geom.length > 0 else line_geom)) if False else 0
            # Actually, project() returns distance in the same units as the geometry (degrees)
            # We need to convert to km. Let's use a different approach:
            # Find the point on the line at this projected distance, then measure actual line length to that point
            projected_pt = line_geom.interpolate(pos)
            # Calculate the length of the line from start to this projected point
            if line_geom.geom_type == 'LineString':
                coords = list(line_geom.coords)
                cumul = 0
                for i in range(1, len(coords)):
                    seg_start = Point(coords[i-1])
                    seg_end = Point(coords[i])
                    seg_len = dist_km(seg_start, seg_end)
                    if cumul + seg_len >= pos * 111000:  # rough check
                        break
                    cumul += seg_len
                # This is getting complex. Let's just use the fraction approach.
            
            # Simpler: use the fraction of total length
            if line_geom.length > 0:
                fraction = pos / line_geom.length
                total_km = line_length_km(line_geom)
                pos_km = fraction * total_km
            else:
                pos_km = 0
        except:
            pos_km = 0
        
        results.append({
            'name': str(s.get('name_en', '')).strip(),
            'pos_km': pos_km,
            'pos_frac': pos / line_geom.length if line_geom.length > 0 else 0,
            'geometry': pt,
            'is_hub': s.get('is_hub', False),
            'shink': bool(s.get('shinkansen_interchange', '')),
            'line': line_name,
        })
    
    # Sort by position along line
    results.sort(key=lambda x: x['pos_km'])
    return results

# ============================================================
# For each OR line, project and sort stations
# ============================================================
print("=" * 80)
print("OR LINE GEOMETRY ANALYSIS")
print("=" * 80)

or_line_data = {}
for line_name, geom in line_geoms.items():
    if not line_name.startswith('OR'):
        continue
    stations = or_s[or_s['line_name'] == line_name]
    if len(stations) == 0:
        continue
    total_len = line_length_km(geom)
    projected = project_stations(geom, stations, line_name)
    or_line_data[line_name] = {
        'geom': geom,
        'total_km': total_len,
        'stations': projected,
    }
    print(f"  {line_name}: {total_len:.1f} km, {len(projected)} stations")

# ============================================================
# Find OR Main Line: project all stations, find Chuo and destinations
# ============================================================
print("\n" + "=" * 80)
print("OR MAIN LINE — Stations ordered by line geometry position")
print("=" * 80)

main_line = or_line_data.get('OR Main Line')
if main_line:
    # Find Chuo position
    chuo_pos = None
    for s in main_line['stations']:
        if s['name'] == 'Okami Chuo':
            chuo_pos = s['pos_km']
            break
    
    print(f"\n  Okami Chuo at {chuo_pos:.1f} km along line (total line: {main_line['total_km']:.1f} km)")
    
    # Show all stations sorted by position, with distance from Chuo
    print(f"\n  {'Position':>8s} {'From Chuo':>9s}  {'Station':<25s} {'Hub':>4s} {'Shink':>5s}")
    print(f"  {'-'*60}")
    for s in main_line['stations']:
        from_chuo = s['pos_km'] - chuo_pos
        hub = 'HUB' if s['is_hub'] else ''
        shink = 'SHINK' if s['shink'] else ''
        marker = ''
        if s['name'] in ['Okami Chuo', 'Yonezawa', 'Tokuyama', 'Akita', 'Minami Okami', 'Okami-Tobe']:
            marker = ' <<<<'
        print(f"  {s['pos_km']:>7.1f}km {from_chuo:>+8.1f}km  {s['name']:<25s} {hub:>4s} {shink:>5s}{marker}")

# ============================================================
# Similarly for private lines
# ============================================================
print("\n" + "=" * 80)
print("PRIVATE LINE GEOMETRY ANALYSIS")
print("=" * 80)

priv_line_data = {}
for line_name, geom in line_geoms.items():
    if line_name.startswith('OR') or line_name.startswith('Tokuyama Line'):
        continue
    stations = priv[priv['line_name'] == line_name]
    if len(stations) == 0:
        continue
    total_len = line_length_km(geom)
    projected = project_stations(geom, stations, line_name)
    priv_line_data[line_name] = {
        'geom': geom,
        'total_km': total_len,
        'stations': projected,
    }
    print(f"  {line_name}: {total_len:.1f} km, {len(projected)} stations")

# ============================================================
# CORRIDOR COMPARISON using line geometry
# ============================================================
print("\n" + "=" * 80)
print("CORRIDOR COMPARISON (using line geometry)")
print("=" * 80)

# For OR: find the route distance from Chuo to each destination
# For Private: use the full line geometry length

corridors = [
    {
        'name': 'Okami → Akita',
        'or_line': 'OR Main Line',
        'or_dest': 'Akita',
        'or_speed': 130,
        'priv': [('Akitetsu Akita Line', 110)],
    },
    {
        'name': 'Okami → Yamagata',
        'or_line': 'OR Yamagata Line',
        'or_dest': 'Hon-Yamagata',
        'or_speed': 120,
        'priv': [('Yometsu Main Line', 110)],
    },
    {
        'name': 'Okami → Fukushima',
        'or_line': 'OR Fukushima Line',
        'or_dest': 'Fukushima',
        'or_speed': 130,
        'priv': [('Fukukyu Fukushima Line', 110), ('Fukukyu Tomioka Line', 100)],
    },
    {
        'name': 'Okami → Yonezawa',
        'or_line': 'OR Main Line',
        'or_dest': 'Yonezawa',
        'or_speed': 130,
        'priv': [('Yometsu Main Line', 110)],
    },
    {
        'name': 'Okami → Okazaki',
        'or_line': 'OR Okazaki Line',
        'or_dest': 'Okazaki',
        'or_speed': 130,
        'priv': [('Okaden Okazaki Line', 100), ('Okaden Toyohama Line', 100)],
    },
    {
        'name': 'Okami → Tokuyama',
        'or_line': 'OR Main Line',
        'or_dest': 'Tokuyama',
        'or_speed': 130,
        'priv': [('Toukai Main Line', 110), ('Tokuden Main Line', 100), ('Tokuden Sakae Line', 100)],
    },
]

for c in corridors:
    print(f"\n{'─'*80}")
    print(f"  {c['name']}")
    print(f"{'─'*80}")
    
    # --- OR route distance using line geometry ---
    or_line = or_line_data.get(c['or_line'])
    if or_line:
        # Find Chuo and destination positions
        chuo_pos = None
        dest_pos = None
        for s in or_line['stations']:
            if s['name'] == 'Okami Chuo':
                chuo_pos = s['pos_km']
            if s['name'] == c['or_dest']:
                dest_pos = s['pos_km']
        
        if chuo_pos is not None and dest_pos is not None:
            or_route_km = abs(dest_pos - chuo_pos)
        else:
            # If Chuo not on this line, use full line length
            or_route_km = or_line['total_km']
            if chuo_pos is None:
                print(f"  WARNING: Okami Chuo not found on {c['or_line']}")
            if dest_pos is None:
                print(f"  WARNING: {c['or_dest']} not found on {c['or_line']}")
                # Try partial match
                for s in or_line['stations']:
                    if c['or_dest'].lower() in s['name'].lower():
                        dest_pos = s['pos_km']
                        print(f"    Found partial match: {s['name']} at {s['pos_km']:.1f} km")
                        or_route_km = abs(dest_pos - chuo_pos) if chuo_pos else 0
                        break
        
        or_time = or_route_km / c['or_speed'] * 60 if or_route_km > 0 else 0
        
        # OR ridership: only stations between Chuo and destination
        if chuo_pos is not None and dest_pos is not None:
            lo = min(chuo_pos, dest_pos)
            hi = max(chuo_pos, dest_pos)
            or_segment_stations = [s for s in or_line['stations'] if lo - 0.5 <= s['pos_km'] <= hi + 0.5]
            or_names = [s['name'] for s in or_segment_stations]
            or_r = r[(r['system'] == 'OR') & (r['name'].isin(or_names))]
            or_ridership = or_r['daily_ridership'].sum()
            or_n_stations = len(set(or_names))
        else:
            or_ridership = 0
            or_n_stations = 0
        
        print(f"\n  OR: {c['or_line']}")
        print(f"    Route: {or_route_km:.1f} km (Chuo at {chuo_pos:.1f}km, {c['or_dest']} at {dest_pos:.1f}km)")
        print(f"    Stations: {or_n_stations}")
        print(f"    Express time: {or_time:.1f} min @ {c['or_speed']} km/h")
        print(f"    Ridership: {or_ridership:,} daily")
    else:
        print(f"\n  OR: {c['or_line']} NOT FOUND IN LINE DATA")
        or_route_km = 0; or_time = 0; or_ridership = 0; or_n_stations = 0
    
    # --- Private route distance using line geometry ---
    priv_total_km = 0
    priv_total_ridership = 0
    priv_total_stations = 0
    priv_total_time = 0
    
    for priv_line_name, priv_speed in c['priv']:
        priv_line = priv_line_data.get(priv_line_name)
        if priv_line:
            length = priv_line['total_km']
            priv_total_km += length
            priv_total_time += length / priv_speed * 60
            
            priv_names = [s['name'] for s in priv_line['stations']]
            priv_r = r[(r['system'] == 'Private') & (r['name'].isin(priv_names))]
            priv_ridership = priv_r['daily_ridership'].sum()
            priv_total_ridership += priv_ridership
            priv_total_stations += len(set(priv_names))
            
            print(f"\n  Private: {priv_line_name}")
            print(f"    Route: {length:.1f} km")
            print(f"    Stations: {len(set(priv_names))}")
            print(f"    Express time: {length / priv_speed * 60:.1f} min @ {priv_speed} km/h")
            print(f"    Ridership: {priv_ridership:,} daily")
        else:
            print(f"\n  Private: {priv_line_name} NOT FOUND IN LINE DATA")
    
    # --- Comparison ---
    ratio = priv_total_ridership / or_ridership if or_ridership > 0 else 0
    time_diff = priv_total_time - or_time if or_time > 0 else 0
    
    print(f"\n  --- Comparison ---")
    print(f"    {'':>20s} {'OR':>12s}  {'Private':>12s}")
    print(f"    {'-'*50}")
    print(f"    {'Route length':>20s} {or_route_km:>10.1f} km  {priv_total_km:>10.1f} km")
    print(f"    {'Stations':>20s} {or_n_stations:>12d}  {priv_total_stations:>12d}")
    print(f"    {'Express time':>20s} {or_time:>10.1f} min  {priv_total_time:>10.1f} min")
    print(f"    {'Ridership':>20s} {or_ridership:>12,}  {priv_total_ridership:>12,}")
    print(f"    {'Private/OR ratio':>20s} {'':>12s}  {ratio:>11.2f}x")
    
    if or_time > 0 and priv_total_time > 0:
        if priv_total_time < or_time:
            print(f"    Private is {or_time - priv_total_time:.1f} min FASTER")
        else:
            print(f"    OR is {priv_total_time - or_time:.1f} min faster")

# ============================================================
# SUMMARY
# ============================================================
print(f"\n{'='*80}")
print("SUMMARY — Intercity Corridor Competition (line geometry)")
print("=" * 80)
print(f"\n  {'Corridor':<22s} {'OR km':>7s} {'Priv km':>8s} {'OR time':>8s} {'Priv time':>9s} {'Winner':>8s} {'Ratio':>6s}")
print(f"  {'-'*75}")

for c in corridors:
    or_line = or_line_data.get(c['or_line'])
    or_route_km = 0; or_time = 0; or_ridership = 0
    
    if or_line:
        chuo_pos = None; dest_pos = None
        for s in or_line['stations']:
            if s['name'] == 'Okami Chuo':
                chuo_pos = s['pos_km']
            if s['name'] == c['or_dest']:
                dest_pos = s['pos_km']
        if chuo_pos is not None and dest_pos is not None:
            or_route_km = abs(dest_pos - chuo_pos)
            or_time = or_route_km / c['or_speed'] * 60
            lo, hi = min(chuo_pos, dest_pos), max(chuo_pos, dest_pos)
            or_names = [s['name'] for s in or_line['stations'] if lo - 0.5 <= s['pos_km'] <= hi + 0.5]
            or_r = r[(r['system'] == 'OR') & (r['name'].isin(or_names))]
            or_ridership = or_r['daily_ridership'].sum()
    
    priv_total_km = 0; priv_total_time = 0; priv_total_ridership = 0
    for priv_line_name, priv_speed in c['priv']:
        priv_line = priv_line_data.get(priv_line_name)
        if priv_line:
            priv_total_km += priv_line['total_km']
            priv_total_time += priv_line['total_km'] / priv_speed * 60
            priv_names = [s['name'] for s in priv_line['stations']]
            priv_r = r[(r['system'] == 'Private') & (r['name'].isin(priv_names))]
            priv_total_ridership += priv_r['daily_ridership'].sum()
    
    ratio = priv_total_ridership / or_ridership if or_ridership > 0 else 0
    winner = "Private" if priv_total_time < or_time else "OR"
    
    print(f"  {c['name']:<22s} {or_route_km:>6.1f}km {priv_total_km:>7.1f}km {or_time:>7.1f}m {priv_total_time:>8.1f}m {winner:>8s} {ratio:>5.2f}x")
