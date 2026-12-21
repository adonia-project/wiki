import sqlite3, sys, math
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

def parse_geom(blob):
    """Parse GeoPackage point geometry to (lat, lon)"""
    import struct
    if blob[:2] != b'GP':
        return None
    wkb = blob[8:]
    if len(wkb) < 21:
        return None
    byte_order = wkb[0]
    fmt = '<' if byte_order == 1 else '>'
    geom_type = struct.unpack(fmt + 'I', wkb[1:5])[0]
    if geom_type != 1:  # Point
        return None
    lon = struct.unpack(fmt + 'd', wkb[5:13])[0]
    lat = struct.unpack(fmt + 'd', wkb[13:21])[0]
    return (lat, lon)

# Load all stations from all GeoPackages
stations = []  # (name_en, system, line_name, lat, lon)

# OR
conn = sqlite3.connect(f'{base}\\OR Railways\\OR Stations v5c.gpkg')
cur = conn.cursor()
cur.execute('SELECT name_en, line_name, geom FROM "OR Stations"')
for name_en, line_name, geom in cur.fetchall():
    coords = parse_geom(geom) if geom else None
    if coords:
        stations.append((name_en, 'OR', line_name, coords[0], coords[1]))
conn.close()

# Metro
conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
table = cur.fetchone()[0]
cur.execute(f'SELECT name_en, line_code, geom FROM "{table}"')
for name_en, line_code, geom in cur.fetchall():
    coords = parse_geom(geom) if geom else None
    if coords:
        stations.append((name_en, 'Metro', f'Line {line_code}', coords[0], coords[1]))
conn.close()

# Private
conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
cur = conn.cursor()
cur.execute('SELECT name_en, line_name, geom FROM "Private Railways Stations"')
for name_en, line_name, geom in cur.fetchall():
    coords = parse_geom(geom) if geom else None
    if coords:
        stations.append((name_en, 'Private', line_name, coords[0], coords[1]))
conn.close()

# Group by name_en
name_groups = defaultdict(list)
for name, sys, line, lat, lon in stations:
    name_groups[name].append((sys, line, lat, lon))

# Find shared names (same name on different lines/systems)
shared = {name: locs for name, locs in name_groups.items() if len(locs) > 1}

print(f"Total stations: {len(stations)}")
print(f"Unique names: {len(name_groups)}")
print(f"Shared names (2+ lines): {len(shared)}")

# For each shared name, check distances
print(f"\n{'='*80}")
print(f"SHARED STATION NAMES — DISTANCE CHECK")
print(f"{'='*80}")

# Separate into: same location (<0.5km) and different location (>=0.5km)
same_loc = []
diff_loc = []

for name, locs in sorted(shared.items()):
    distances = []
    for i in range(len(locs)):
        for j in range(i+1, len(locs)):
            sys1, line1, lat1, lon1 = locs[i]
            sys2, line2, lat2, lon2 = locs[j]
            d = haversine(lat1, lon1, lat2, lon2)
            distances.append((d, locs[i], locs[j]))

    max_d = max(distances, key=lambda x: x[0])[0]
    if max_d >= 0.5:
        diff_loc.append((name, distances))
    else:
        same_loc.append((name, distances))

print(f"\n--- SAME LOCATION (<0.5 km): {len(same_loc)} ---")
for name, distances in sorted(same_loc, key=lambda x: x[0]):
    sys_lines = set()
    for d, (s1, l1, _, _), (s2, l2, _, _) in distances:
        sys_lines.add(f"{s1} {l1}")
        sys_lines.add(f"{s2} {l2}")
    max_d = max(d for d, _, _ in distances)
    print(f"  {name:35s} | max {max_d:.3f} km | {', '.join(sorted(sys_lines))}")

print(f"\n--- DIFFERENT LOCATION (>=0.5 km): {len(diff_loc)} ---")
for name, distances in sorted(diff_loc, key=lambda x: x[0]):
    print(f"\n  {name}:")
    for d, (s1, l1, lat1, lon1), (s2, l2, lat2, lon2) in sorted(distances, key=lambda x: -x[0]):
        print(f"    {d:6.2f} km | {s1} {l1} ({lat1:.4f}, {lon1:.4f}) ↔ {s2} {l2} ({lat2:.4f}, {lon2:.4f})")
