import geopandas as gpd, sys, math
from shapely.geometry import LineString, Point
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load all line geometries using geopandas
lines = {}  # name -> (system, shapely LineString)

# Metro
gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
for _, row in gdf.iterrows():
    name = f'Metro {row["letter code"]} ({row["Name"]})'
    lines[name] = ('Metro', row.geometry)

# Private
gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')
for _, row in gdf.iterrows():
    name = f'Private {row["line_name"]}'
    lines[name] = ('Private', row.geometry)

# OR
gdf = gpd.read_file(f'{base}\\OR Railways\\Okami City Netwrok.gpkg', layer='Okami City Netwrok')
for _, row in gdf.iterrows():
    name = f'OR {row["Line Name"]}'
    lines[name] = ('OR', row.geometry)

print(f'Loaded {len(lines)} line geometries')

def bearing_at_point(line, point, tolerance=0.001):
    """Get bearing of the line segment closest to the given point"""
    coords = list(line.coords)
    min_dist = float('inf')
    best_seg = None
    for i in range(len(coords) - 1):
        p1, p2 = coords[i], coords[i+1]
        seg = LineString([p1, p2])
        d = seg.distance(point)
        if d < min_dist:
            min_dist = d
            best_seg = (p1, p2)
    if best_seg is None:
        return None
    p1, p2 = best_seg
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    return math.degrees(math.atan2(dx, dy))

def angle_between_bearings(b1, b2):
    diff = abs(b1 - b2) % 360
    if diff > 180:
        diff = 360 - diff
    return diff

# Find all intersections
print('\n=== DETECTING JUNCTION NODES ===')
print('(Angle filter: <=45 deg = valid junction, >45 deg = crossing only)\n')

junctions = []
line_list = list(lines.items())

for i in range(len(line_list)):
    name1, (sys1, line1) = line_list[i]
    for j in range(i+1, len(line_list)):
        name2, (sys2, line2) = line_list[j]

        # Bounding box check
        b1 = line1.bounds
        b2 = line2.bounds
        if b1[2] < b2[0] or b1[0] > b2[2] or b1[3] < b2[1] or b1[1] > b2[3]:
            continue

        try:
            intersection = line1.intersection(line2)
        except:
            continue

        if intersection.is_empty:
            continue

        if intersection.geom_type == 'Point':
            points = [intersection]
        elif intersection.geom_type == 'MultiPoint':
            points = list(intersection.geoms)
        elif intersection.geom_type == 'GeometryCollection':
            points = [g for g in intersection.geoms if g.geom_type == 'Point']
        else:
            continue

        for pt in points:
            b1 = bearing_at_point(line1, pt)
            b2 = bearing_at_point(line2, pt)
            if b1 is None or b2 is None:
                continue
            angle = angle_between_bearings(b1, b2)
            is_junction = angle <= 45.0
            junctions.append({
                'line1': name1, 'line2': name2,
                'sys1': sys1, 'sys2': sys2,
                'lat': pt.y, 'lon': pt.x,
                'angle': angle, 'is_junction': is_junction
            })

junctions.sort(key=lambda x: x['angle'])

junction_count = sum(1 for j in junctions if j['is_junction'])
crossing_count = sum(1 for j in junctions if not j['is_junction'])
print(f'Total intersections: {len(junctions)}')
print(f'  Junctions (<=45 deg): {junction_count}')
print(f'  Crossings (>45 deg): {crossing_count}')

print(f'\n=== JUNCTION NODES (<=45 deg) ===\n')
for j in junctions:
    if j['is_junction']:
        print(f'  {j["lat"]:.4f}, {j["lon"]:.4f} | {j["angle"]:.1f} deg')
        print(f'    {j["line1"]}')
        print(f'    {j["line2"]}')
        print()

print(f'\n=== CROSSINGS (>45 deg, NOT junctions) ===\n')
for j in junctions:
    if not j['is_junction']:
        print(f'  {j["lat"]:.4f}, {j["lon"]:.4f} | {j["angle"]:.1f} deg')
        print(f'    {j["line1"]}')
        print(f'    {j["line2"]}')
        print()
