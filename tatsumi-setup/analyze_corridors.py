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

def find_nearby(pt, max_dist=0.3):
    results = []
    for _, row in or_s.iterrows():
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'OR', str(row.get('name_en', '')).strip(), str(row.get('line_name', '')).strip()))
    for _, row in priv.iterrows():
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'Private', str(row.get('name_en', '')).strip(), str(row.get('line_name', '')).strip()))
    results.sort()
    return results

# ============================================================
# For each corridor, identify:
# 1. OR line(s) serving it
# 2. Private line(s) competing
# 3. Stations on each (from Okami city to destination city)
# 4. Line length, speed estimate, travel time
# 5. Ridership at shared hubs
# ============================================================

corridors = {
    'Okami ↔ Akita': {
        'or_lines': ['OR Main Line'],
        'or_dest': 'Akita',
        'or_dest_dist': 81.6,  # km from Chuo
        'priv_lines': ['Akitetsu Akita Line'],
        'priv_dest': None,  # need to find
    },
    'Okami ↔ Yamagata': {
        'or_lines': ['OR Yamagata Line'],
        'or_dest': 'Shin-Yamagata',
        'or_dest_dist': None,
        'priv_lines': ['Yometsu Main Line'],
        'priv_dest': 'Yonezawa',
    },
    'Okami ↔ Fukushima City': {
        'or_lines': ['OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 'OR Fukushima Line'],
        'or_dest': 'Fukushima',
        'or_dest_dist': None,
        'priv_lines': ['Fukukyu Fukushima Line', 'Fukukyu Tomioka Line'],
        'priv_dest': None,
    },
    'Okami ↔ Yonezawa': {
        'or_lines': ['OR Main Line'],
        'or_dest': 'Yonezawa',
        'or_dest_dist': 35.7,
        'priv_lines': ['Yometsu Main Line'],
        'priv_dest': 'Yonezawa',
    },
    'Okami ↔ Okazaki': {
        'or_lines': ['OR Okazaki Line'],
        'or_dest': 'Okazaki',
        'or_dest_dist': None,
        'priv_lines': ['Okaden Okazaki Line', 'Okaden Toyohama Line'],
        'priv_dest': 'Okazaki',
    },
    'Okami ↔ Tokuyama': {
        'or_lines': ['OR Main Line'],
        'or_dest': 'Tokuyama',
        'or_dest_dist': 63.1,
        'priv_lines': ['Toukai Main Line', 'Tokuden Main Line', 'Tokuden Sakae Line'],
        'priv_dest': None,
    },
}

for corridor_name, info in corridors.items():
    print("=" * 80)
    print(f"CORRIDOR: {corridor_name}")
    print("=" * 80)

    # --- OR side ---
    print(f"\n  --- OR ---")
    or_total_len = 0
    or_total_stations = 0
    or_total_ridership = 0
    for or_line_name in info['or_lines']:
        stations = or_s[or_s['line_name'] == or_line_name].sort_values('sequence')
        geom = line_geoms.get(or_line_name)
        length = line_length_km(geom) if geom else 0
        or_total_len += length
        or_total_stations += len(stations)
        
        # Get ridership for these stations
        station_names = stations['name_en'].tolist()
        or_r = r[(r['system'] == 'OR') & (r['name'].isin(station_names))]
        or_ridership = or_r['daily_ridership'].sum()
        or_total_ridership += or_ridership
        
        print(f"    {or_line_name}: {len(stations)} stations, {length:.1f} km, {or_ridership:,} daily")
        
        # Show key stations (first, last, hubs)
        for _, s in stations.iterrows():
            name = str(s.get('name_en', '')).strip()
            dist_c = s.get('dist_from_chuo_km', 0)
            hub = 'HUB' if s.get('is_hub', False) else ''
            shink = 'SHINK' if s.get('shinkansen_interchange', '') else ''
            if hub or shink or name in [info['or_dest'], 'Okami Chuo'] or name == stations.iloc[-1]['name_en']:
                print(f"      {name:<30s} dist_chuo={dist_c:>5.1f}km {hub} {shink}")

    # --- Private side ---
    print(f"\n  --- Private ---")
    priv_total_len = 0
    priv_total_stations = 0
    priv_total_ridership = 0
    for priv_line_name in info['priv_lines']:
        stations = priv[priv['line_name'] == priv_line_name].sort_values('sequence')
        geom = line_geoms.get(priv_line_name)
        length = line_length_km(geom) if geom else 0
        priv_total_len += length
        priv_total_stations += len(stations)
        
        station_names = stations['name_en'].tolist()
        priv_r = r[(r['system'] == 'Private') & (r['name'].isin(station_names))]
        priv_ridership = priv_r['daily_ridership'].sum()
        priv_total_ridership += priv_ridership
        
        print(f"    {priv_line_name}: {len(stations)} stations, {length:.1f} km, {priv_ridership:,} daily")
        
        # Show key stations
        for _, s in stations.iterrows():
            name = str(s.get('name_en', '')).strip()
            r_match = r[(r['system'] == 'Private') & (r['name'] == name)]
            if len(r_match) > 0:
                rm = r_match.iloc[0]
                if rm['n_lines'] >= 2 or rm['daily_ridership'] > 30000:
                    print(f"      {name:<30s} lines={rm['n_lines']} daily={rm['daily_ridership']:>7,}")

    # --- Comparison ---
    or_speed = 130
    priv_speed = 110
    or_time = or_total_len / or_speed * 60 if or_total_len > 0 else 0
    priv_time = priv_total_len / priv_speed * 60 if priv_total_len > 0 else 0
    
    ratio = priv_total_ridership / or_total_ridership if or_total_ridership > 0 else 0

    print(f"\n  --- Comparison ---")
    print(f"    {'':>20s} {'OR':>12s} {'Private':>12s}")
    print(f"    {'-'*48}")
    print(f"    {'Stations':>20s} {or_total_stations:>12d} {priv_total_stations:>12d}")
    print(f"    {'Route length':>20s} {or_total_len:>10.1f} km {priv_total_len:>10.1f} km")
    print(f"    {'Daily ridership':>20s} {or_total_ridership:>12,} {priv_total_ridership:>12,}")
    print(f"    {'Est. express time':>20s} {or_time:>10.1f} min {priv_time:>10.1f} min")
    print(f"    {'Private/OR ratio':>20s} {'':>12s} {ratio:>11.2f}x")
    print()
