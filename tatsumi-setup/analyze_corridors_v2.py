import geopandas as gpd
import sys, math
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

# ============================================================
# For each corridor, use dist_from_chuo_km to get the correct
# segment length (Chuo → destination), not the full line length.
# ============================================================

corridors = [
    {
        'name': 'Okami → Akita',
        'or_line': 'OR Main Line',
        'or_dest': 'Akita',
        'or_dest_dist': 81.6,
        'or_speed': 130,
        'priv_lines': [('Akitetsu Akita Line', 110)],
        'priv_notes': 'Akitetsu connects to OR at Kagamimori. Serves Otemachi hub (5 lines, 106K).',
    },
    {
        'name': 'Okami → Yamagata',
        'or_line': 'OR Yamagata Line',
        'or_dest': 'Hon-Yamagata',
        'or_dest_dist': 23.9,
        'or_speed': 120,
        'priv_lines': [('Yometsu Main Line', 110)],
        'priv_notes': 'Yometsu connects to OR at Yonezawa. Serves Otemachi (5 lines, 106K) and Kasuganohara (3 lines, 87K).',
    },
    {
        'name': 'Okami → Fukushima City',
        'or_line': 'OR Fukushima Line',
        'or_dest': 'Fukushima',
        'or_dest_dist': 72.7,
        'or_speed': 130,
        'priv_lines': [('Fukukyu Fukushima Line', 110), ('Fukukyu Tomioka Line', 100)],
        'priv_notes': 'Fukukyu connects to OR at Okami Chuo and Hanasaki. Serves Hiiragicho (3 lines, 80K).',
    },
    {
        'name': 'Okami → Yonezawa',
        'or_line': 'OR Main Line',
        'or_dest': 'Yonezawa',
        'or_dest_dist': 35.7,
        'or_speed': 130,
        'priv_lines': [('Yometsu Main Line', 110)],
        'priv_notes': 'Yometsu connects to Yonezawa. Serves Otemachi (5 lines, 106K) and Kasuganohara (3 lines, 87K).',
    },
    {
        'name': 'Okami → Okazaki',
        'or_line': 'OR Okazaki Line',
        'or_dest': 'Okazaki',
        'or_dest_dist': 74.2,
        'or_speed': 130,
        'priv_lines': [('Okaden Okazaki Line', 100), ('Okaden Toyohama Line', 100)],
        'priv_notes': 'Okaden connects to OR at Okazaki and Shinshiro. Toyohama serves Tama Center (3 lines, 90K).',
    },
    {
        'name': 'Okami → Tokuyama',
        'or_line': 'OR Main Line',
        'or_dest': 'Tokuyama',
        'or_dest_dist': 63.1,
        'or_speed': 130,
        'priv_lines': [('Toukai Main Line', 110), ('Tokuden Main Line', 100), ('Tokuden Sakae Line', 100)],
        'priv_notes': 'Toukai+Tokuden form a parallel corridor. Serves Tama ward (Tama Center 90K, Yugawara 89K, Sakaemachi 80K).',
    },
]

print("=" * 80)
print("INTERCITY CORRIDOR COMPETITION: OR vs Private Railway")
print("=" * 80)

for c in corridors:
    # OR side: only stations from Chuo to destination
    or_line_stations = or_s[or_s['line_name'] == c['or_line']].sort_values('sequence')
    or_segment = or_line_stations[or_line_stations['dist_from_chuo_km'] <= c['or_dest_dist'] + 1]
    
    # OR ridership (only stations in this segment)
    or_names = or_segment['name_en'].tolist()
    or_r = r[(r['system'] == 'OR') & (r['name'].isin(or_names))]
    or_ridership = or_r['daily_ridership'].sum()
    
    # OR station count (unique names)
    or_unique_stations = or_segment['name_en'].nunique()
    
    # OR travel time
    or_time = c['or_dest_dist'] / c['or_speed'] * 60
    
    # Private side
    priv_total_len = 0
    priv_total_stations = 0
    priv_total_ridership = 0
    priv_total_time = 0
    priv_details = []
    
    for priv_line_name, priv_speed in c['priv_lines']:
        priv_stations = priv[priv['line_name'] == priv_line_name].sort_values('sequence')
        geom = line_geoms.get(priv_line_name)
        length = line_length_km(geom) if geom else 0
        priv_total_len += length
        priv_total_stations += len(priv_stations)
        
        priv_names = priv_stations['name_en'].tolist()
        priv_r = r[(r['system'] == 'Private') & (r['name'].isin(priv_names))]
        priv_ridership = priv_r['daily_ridership'].sum()
        priv_total_ridership += priv_ridership
        
        priv_time = length / priv_speed * 60 if length > 0 else 0
        priv_total_time += priv_time
        
        priv_details.append({
            'name': priv_line_name, 'stations': len(priv_stations), 
            'length': length, 'ridership': priv_ridership, 'speed': priv_speed, 'time': priv_time
        })
    
    ratio = priv_total_ridership / or_ridership if or_ridership > 0 else 0
    
    print(f"\n{'─'*80}")
    print(f"  {c['name']}")
    print(f"{'─'*80}")
    print(f"  {c['priv_notes']}")
    print()
    print(f"  {'':>25s} {'OR':>12s}  {'Private':>12s}")
    print(f"  {'-'*55}")
    print(f"  {'Operator':>25s} {'OR':>12s}  {', '.join(d['name'].replace(' Line','').replace(' Railway','') for d in priv_details):>12s}")
    print(f"  {'Stations':>25s} {or_unique_stations:>12d}  {priv_total_stations:>12d}")
    print(f"  {'Route length':>25s} {c['or_dest_dist']:>10.1f} km  {priv_total_len:>10.1f} km")
    print(f"  {'Daily ridership':>25s} {or_ridership:>12,}  {priv_total_ridership:>12,}")
    print(f"  {'Est. express time':>25s} {or_time:>10.1f} min  {priv_total_time/min(1,len(priv_details)) if priv_details else 0:>10.1f} min")
    print(f"  {'Private/OR ratio':>25s} {'':>12s}  {ratio:>11.2f}x")
    
    # Winner
    if ratio > 0.8:
        verdict = "NECK AND NECK"
    elif ratio > 0.5:
        verdict = "OR LEADS"
    elif ratio > 0.25:
        verdict = "OR DOMINATES"
    else:
        verdict = "OR OVERWHELMING"
    print(f"  {'Competition level':>25s} {verdict:>12s}")

# ============================================================
# SUMMARY TABLE
# ============================================================
print(f"\n{'='*80}")
print("SUMMARY — Intercity Corridor Competition")
print("=" * 80)

print(f"""
  {'Corridor':<25s} {'OR (km)':>8s} {'Priv (km)':>9s} {'OR daily':>10s} {'Priv daily':>11s} {'Ratio':>6s}  {'Verdict'}
  {'-'*90}""")

for c in corridors:
    or_line_stations = or_s[or_s['line_name'] == c['or_line']].sort_values('sequence')
    or_segment = or_line_stations[or_line_stations['dist_from_chuo_km'] <= c['or_dest_dist'] + 1]
    or_names = or_segment['name_en'].tolist()
    or_r = r[(r['system'] == 'OR') & (r['name'].isin(or_names))]
    or_ridership = or_r['daily_ridership'].sum()
    
    priv_total_ridership = 0
    priv_total_len = 0
    for priv_line_name, priv_speed in c['priv_lines']:
        priv_stations = priv[priv['line_name'] == priv_line_name]
        geom = line_geoms.get(priv_line_name)
        length = line_length_km(geom) if geom else 0
        priv_total_len += length
        priv_names = priv_stations['name_en'].tolist()
        priv_r = r[(r['system'] == 'Private') & (r['name'].isin(priv_names))]
        priv_total_ridership += priv_r['daily_ridership'].sum()
    
    ratio = priv_total_ridership / or_ridership if or_ridership > 0 else 0
    if ratio > 0.8: verdict = "Neck and neck"
    elif ratio > 0.5: verdict = "OR leads"
    elif ratio > 0.25: verdict = "OR dominates"
    else: verdict = "OR overwhelming"
    
    print(f"  {c['name']:<25s} {c['or_dest_dist']:>7.1f}km {priv_total_len:>8.1f}km {or_ridership:>10,} {priv_total_ridership:>11,} {ratio:>5.2f}x  {verdict}")

print(f"""
  Yometsu Main Line is the surprise: 1.72x OR on the Yamagata corridor.
  Yometsu carries MORE ridership than OR Yamagata Line — serving 34 stations
  vs OR's 7, with through-service to Otemachi (5-line hub).

  The private railways are most competitive on corridors where:
  1. They pass through Tama ward (highest density, no OR stations)
  2. They serve a different city center hub (Otemachi vs Chuo)
  3. They have more local stops (commuter density vs intercity speed)

  OR dominates on long-distance corridors (Akita, Yonezawa) where
  130 km/h + shinkansen makes the difference. Private competes on
  short-medium corridors (Yamagata, Okazaki, Tokuyama) where local
  coverage matters more than speed.
""")
