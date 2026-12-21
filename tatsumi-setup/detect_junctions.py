import sqlite3, struct, sys, math
from shapely.geometry import LineString, Point
from shapely.wkb import loads as wkb_loads
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load all line geometries
lines = {}  # line_name -> (system, LineString)

# Metro
conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg')
cur = conn.cursor()
cur.execute('SELECT "letter code", Name, geom FROM "00_OKAMI METRO"')
for row in cur.fetchall():
    code, name, geom_blob = row
    # Parse GeoPackage WKB (skip 8-byte GP header)
    wkb = geom_blob[8:]  # Skip GP header: 'GP' + version + srs_id
    line = wkb_loads(wkb)
    lines[f'Metro {code} ({name})'] = ('Metro', line)
conn.close()

# Private
conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS.gpkg')
cur = conn.cursor()
cur.execute('SELECT line_name, geometry FROM "01_OKAMI PRIVATE RAILWAYS"')
for row in cur.fetchall():
    name, geom_blob = row
    wkb = geom_blob[8:]
    line = wkb_loads(wkb)
    lines[f'Private {name}'] = ('Private', line)
conn.close()

# OR
conn = sqlite3.connect(f'{base}\\OR Railways\\Okami City Netwrok.gpkg')
cur = conn.cursor()
cur.execute('SELECT "Line Name", geometry FROM "Okami City Netwrok"')
for row in cur.fetchall():
    name, geom_blob = row
    wkb = geom_blob[8:]
    line = wkb_loads(wkb)
    lines[f'OR {name}'] = ('OR', line)
conn.close()

print(f"Loaded {len(lines)} line geometries")

# Function to calculate bearing at a point on a line
def bearing_at_point(line, point, tolerance=0.001):
    """Get the bearing (direction) of the line at the given point"""
    coords = list(line.coords)
    # Find the segment closest to the point
    min_dist = float('inf')
    best_seg = None
    for i in range(len(coords) - 1):
        p1 = coords[i]
        p2 = coords[i+1]
        seg = LineString([p1, p2])
        d = seg.distance(point)
        if d < min_dist:
            min_dist = d
            best_seg = (p1, p2)
    if best_seg is None:
        return None
    p1, p2 = best_seg
    # Bearing in degrees
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    return math.degrees(math.atan2(dx, dy))

def angle_between_bearings(b1, b2):
    """Smallest angle between two bearings (0-180)"""
    diff = abs(b1 - b2) % 360
    if diff > 180:
        diff = 360 - diff
    return diff

# Find all intersections between line pairs
print("\n=== DETECTING JUNCTION NODES ===")
print("(Angle filter: ≤45° = valid junction, >45° = crossing only)\n")

junctions = []
line_list = list(lines.items())

for i in range(len(line_list)):
    name1, (sys1, line1) = line_list[i]
    for j in range(i+1, len(line_list)):
        name2, (sys2, line2) = line_list[j]

        # Quick bounding box check
        if not line1.bounds[2] >= line2.bounds[0] and not line1.bounds[0] <= line2.bounds[2]:
            continue
        if not line1.bounds[3] >= line2.bounds[1] and not line1.bounds[1] <= line2.bounds[3]:
            continue

        # Find intersections
        try:
            intersection = line1.intersection(line2)
        except:
            continue

        if intersection.is_empty:
            continue

        # Handle Point or MultiPoint intersections
        if intersection.geom_type == 'Point':
            points = [intersection]
        elif intersection.geom_type == 'MultiPoint':
            points = list(intersection.geoms)
        elif intersection.geom_type == 'GeometryCollection':
            points = [g for g in intersection.geoms if g.geom_type == 'Point']
        else:
            # Lines overlapping — skip for now
            continue

        for pt in points:
            b1 = bearing_at_point(line1, pt)
            b2 = bearing_at_point(line2, pt)
            if b1 is None or b2 is None:
                continue
            angle = angle_between_bearings(b1, b2)

            is_junction = angle <= 45.0
            junctions.append({
                'line1': name1,
                'line2': name2,
                'sys1': sys1,
                'sys2': sys2,
                'lat': pt.y,
                'lon': pt.x,
                'angle': angle,
                'is_junction': is_junction
            })

# Sort by angle (junctions first)
junctions.sort(key=lambda x: x['angle'])

# Print results
junction_count = sum(1 for j in junctions if j['is_junction'])
crossing_count = sum(1 for j in junctions if not j['is_junction'])
print(f"Total intersections found: {len(junctions)}")
print(f"  Junctions (≤45°): {junction_count}")
print(f"  Crossings (>45°): {crossing_count}")

print(f"\n=== JUNCTION NODES (≤45°) ===\n")
for j in junctions:
    if j['is_junction']:
        print(f"  {j['lat']:.4f}, {j['lon']:.4f} — {j['angle']:.1f}°")
        print(f"    {j['line1']} ↔ {j['line2']}")

print(f"\n=== CROSSINGS (>45°, NOT junctions) ===\n")
for j in junctions:
    if not j['is_junction']:
        print(f"  {j['lat']:.4f}, {j['lon']:.4f} — {j['angle']:.1f}°")
        print(f"    {j['line1']} ↔ {j['line2']}")
