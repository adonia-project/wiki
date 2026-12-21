import geopandas as gpd
import sys, math
from shapely.geometry import Point, LineString
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load station data
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

# Load line geometries
or_lines = gpd.read_file(base + r'\OR Railways\Okami City Netwrok.gpkg')
metro_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
priv_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')

# Build line geometry lookup
line_geoms = {}
for _, row in or_lines.iterrows():
    line_geoms[str(row.get('Line Name', '')).strip()] = row.geometry
for _, row in metro_lines.iterrows():
    line_geoms[str(row.get('Name', '')).strip()] = row.geometry
for _, row in priv_lines.iterrows():
    line_geoms[str(row.get('line_name', '')).strip()] = row.geometry

def line_length_km(geom):
    """Approximate length in km from degree geometry."""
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
# OR ROUTE: Okami Tobu Airport → Tokuyama Hirao Airport
# Path: OR Okami-Tobu Line → OR Iwashi Line → OR Main Line → OR Tokuyama Hirao Airport Line
# ============================================================
print("=" * 80)
print("OR AIRPORT EXPRESS: Tobu → Hirao")
print("=" * 80)

# Get OR stations on each line in the route
or_route_lines = ['OR Okami-Tobu Line', 'OR Iwashi Line', 'OR Main Line', 'OR Tokuyama Hirao Airport Line']

# Get all OR stations on these lines
or_route_stations = []
for line_name in or_route_lines:
    stations = or_s[or_s['line_name'] == line_name].sort_values('sequence')
    for _, s in stations.iterrows():
        or_route_stations.append({
            'name': str(s.get('name_en', '')).strip(),
            'line': line_name,
            'seq': s.get('sequence', 0),
            'dist_chuo': s.get('dist_from_chuo_km', 0),
            'geometry': s.geometry,
            'is_hub': bool(s.get('is_hub', False)),
        })

# Print all stations on the OR route
print(f"\nOR route stations ({len(or_route_stations)} total):")
for s in or_route_stations:
    hub = 'HUB' if s['is_hub'] else ''
    print(f"  {s['line']:<35s} {s['name']:<30s} dist_chuo={s['dist_chuo']:>6.1f}km {hub}")

# Line lengths
print(f"\nOR route line lengths:")
total_or = 0
for line_name in or_route_lines:
    geom = line_geoms.get(line_name)
    if geom:
        length = line_length_km(geom)
        total_or += length
        print(f"  {line_name:<35s} {length:>6.1f} km")
print(f"  {'TOTAL':<35s} {total_or:>6.1f} km")

# ============================================================
# PRIVATE ROUTE: Okami Tobu Airport → Tokuyama Hirao Airport
# Path: Metro Imaichi (I) → Toukai-Imaichi Rail Link → Toukai Main Line → Tokuden Airport Express
# ============================================================
print("\n" + "=" * 80)
print("PRIVATE AIRPORT EXPRESS: Tobu → Hirao")
print("=" * 80)

# Metro Imaichi stations
imaichi_stations = metro[metro['line_code'] == 'I'].sort_values('sequence')
print(f"\nMetro Imaichi Line (I) — {len(imaichi_stations)} stations:")
for _, s in imaichi_stations.iterrows():
    print(f"  {s['name_en']:<30s} seq={s.get('sequence','?')}")

# Toukai Main Line stations
toukai_stations = priv[priv['line_name'] == 'Toukai Main Line'].sort_values('sequence')
print(f"\nToukai Main Line — {len(toukai_stations)} stations:")
for _, s in toukai_stations.iterrows():
    print(f"  {s['name_en']:<30s} seq={s.get('sequence','?')}")

# Tokuden Airport Express stations
tokuden_airport = priv[priv['line_name'] == 'Tokuden Airport Express Line'].sort_values('sequence')
print(f"\nTokuden Airport Express Line — {len(tokuden_airport)} stations:")
for _, s in tokuden_airport.iterrows():
    print(f"  {s['name_en']:<30s} seq={s.get('sequence','?')}")

# Line lengths
priv_route_lines = ['Imaichi Line', 'Toukai-Imaichi Rail Link', 'Toukai Main Line', 'Tokuden Airport Express Line']
print(f"\nPrivate route line lengths:")
total_priv = 0
for line_name in priv_route_lines:
    geom = line_geoms.get(line_name)
    if geom:
        length = line_length_km(geom)
        total_priv += length
        print(f"  {line_name:<35s} {length:>6.1f} km")
    else:
        print(f"  {line_name:<35s} NOT FOUND")
print(f"  {'TOTAL':<35s} {total_priv:>6.1f} km")

# ============================================================
# SIMULATION: Express service patterns
# ============================================================
print("\n" + "=" * 80)
print("AIRPORT EXPRESS SIMULATION")
print("=" * 80)

# OR Express: stops only at major hubs
# Let's identify the hubs on the OR route
or_express_stops = []
for s in or_route_stations:
    if s['is_hub'] or 'airport' in s['name'].lower() or 'chuo' in s['name'].lower():
        or_express_stops.append(s)

print(f"\n--- OR AIRPORT EXPRESS ---")
print(f"  Stop pattern ({len(or_express_stops)} stops):")
for i, s in enumerate(or_express_stops):
    print(f"    {i+1:>2d}. {s['name']:<30s} [{s['line']}]")

# OR line lengths and speeds
or_speeds = {
    'OR Okami-Tobu Line': 100,
    'OR Iwashi Line': 120,
    'OR Main Line': 130,
    'OR Tokuyama Hirao Airport Line': 100,
}

# Calculate OR travel time
print(f"\n  OR segment breakdown:")
or_time = 0
or_dist = 0
for line_name in or_route_lines:
    geom = line_geoms.get(line_name)
    if geom:
        length = line_length_km(geom)
        speed = or_speeds.get(line_name, 110)
        time = length / speed * 60  # minutes
        or_time += time
        or_dist += length
        print(f"    {line_name:<35s} {length:>6.1f} km @ {speed:>3d} km/h = {time:>5.1f} min")

# Add dwell time (1 min per express stop)
or_dwell = len(or_express_stops) * 1.5
or_total = or_time + or_dwell
print(f"    {'Dwell time':<35s} {len(or_express_stops)} stops × 1.5 min = {or_dwell:.1f} min")
print(f"    {'TOTAL':<35s} {or_dist:>6.1f} km             = {or_total:.1f} min")

# Private Express: stops only at major stations
# Metro Imaichi express stops (major stations only)
imaichi_express = []
for _, s in imaichi_stations.iterrows():
    name = str(s.get('name_en', '')).strip()
    if 'airport' in name.lower() or 'chuo' in name.lower() or 'otemachi' in name.lower() or 'tama' in name.lower():
        imaichi_express.append(name)

# Toukai express stops
toukai_express = []
for _, s in toukai_stations.iterrows():
    name = str(s.get('name_en', '')).strip()
    # Express stops at major junctions
    toukai_express.append(name)  # We'll filter

# Tokuden Airport Express — all stops (it's already an airport express)
tokuden_express = [str(s.get('name_en', '')).strip() for _, s in tokuden_airport.iterrows()]

# Toukai stops — let's pick major ones
toukai_major = []
for _, s in toukai_stations.iterrows():
    name = str(s.get('name_en', '')).strip()
    # Stop at first, last, and every 4th station (express pattern)
    toukai_major.append(name)

print(f"\n--- PRIVATE AIRPORT EXPRESS ---")
print(f"  Metro Imaichi (I) — express stops ({len(imaichi_express)}):")
for name in imaichi_express:
    print(f"    {name}")

print(f"\n  Toukai Main Line — all stops ({len(toukai_major)}):")
for name in toukai_major:
    print(f"    {name}")

print(f"\n  Tokuden Airport Express — all stops ({len(tokuden_express)}):")
for name in tokuden_express:
    print(f"    {name}")

# Private line lengths and speeds
priv_speeds = {
    'Imaichi Line': 90,
    'Toukai-Imaichi Rail Link': 60,
    'Toukai Main Line': 110,
    'Tokuden Airport Express Line': 100,
}

print(f"\n  Private segment breakdown:")
priv_time = 0
priv_dist = 0
for line_name in priv_route_lines:
    geom = line_geoms.get(line_name)
    if geom:
        length = line_length_km(geom)
        speed = priv_speeds.get(line_name, 100)
        time = length / speed * 60
        priv_time += time
        priv_dist += length
        print(f"    {line_name:<35s} {length:>6.1f} km @ {speed:>3d} km/h = {time:>5.1f} min")

# Dwell time
priv_stops = len(imaichi_express) + len(toukai_major) + len(tokuden_express)
priv_dwell = priv_stops * 1.5
priv_total = priv_time + priv_dwell
print(f"    {'Dwell time':<35s} {priv_stops} stops × 1.5 min = {priv_dwell:.1f} min")
print(f"    {'TOTAL':<35s} {priv_dist:>6.1f} km             = {priv_total:.1f} min")

# ============================================================
# COMPARISON
# ============================================================
print("\n" + "=" * 80)
print("COMPARISON")
print("=" * 80)

print(f"""
  {'':>35s} {'OR Express':>15s} {'Private Express':>15s}
  {'-'*65}
  {'Route distance':>35s} {or_dist:>12.1f} km {priv_dist:>12.1f} km
  {'Travel time':>35s} {or_time:>12.1f} min {priv_time:>12.1f} min
  {'Dwell time':>35s} {or_dwell:>12.1f} min {priv_dwell:>12.1f} min
  {'Total time':>35s} {or_total:>12.1f} min {priv_total:>12.1f} min
  {'Express stops':>35s} {len(or_express_stops):>12d}     {priv_stops:>12d}
  {'Average speed':>35s} {or_dist/or_time*60:>12.1f} km/h {priv_dist/priv_time*60:>12.1f} km/h
""")

if or_total < priv_total:
    print(f"  OR Express is {priv_total - or_total:.1f} min faster ({or_dist - priv_dist:+.1f} km {'longer' if or_dist > priv_dist else 'shorter'} route)")
else:
    print(f"  Private Express is {or_total - priv_total:.1f} min faster ({priv_dist - or_dist:+.1f} km {'longer' if priv_dist > or_dist else 'shorter'} route)")
