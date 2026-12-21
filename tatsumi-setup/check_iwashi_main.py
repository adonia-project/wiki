import geopandas as gpd, sys, math
from shapely.geometry import LineString, Point
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

line_geoms = {}
gdf = gpd.read_file(f'{base}\\OR Railways\\Okami City Netwrok.gpkg', layer='Okami City Netwrok')
for _, row in gdf.iterrows():
    line_geoms[f'OR|{row["Line Name"]}'] = row.geometry

def bearing_at_point(line, point):
    coords = list(line.coords)
    min_dist = float('inf')
    best_seg = None
    for i in range(len(coords) - 1):
        seg = LineString([coords[i], coords[i+1]])
        d = seg.distance(point)
        if d < min_dist:
            min_dist = d
            best_seg = (coords[i], coords[i+1])
    if best_seg is None:
        return None
    p1, p2 = best_seg
    return math.degrees(math.atan2(p2[0] - p1[0], p2[1] - p1[1]))

def track_angle(b1, b2):
    diff = abs(b1 - b2) % 360
    if diff > 90:
        diff = 180 - diff
    return diff

# Check ALL intersections between Iwashi and Main Line
iwashi = line_geoms['OR|OR Iwashi Line']
main = line_geoms['OR|OR Main Line']
loop = line_geoms['OR|OR Okami Loop Line']

print("=== Iwashi <-> Main Line ===")
try:
    inter = iwashi.intersection(main)
    print(f"  Intersection type: {inter.geom_type}")
    if inter.is_empty:
        print("  EMPTY - no intersection")
    elif inter.geom_type == 'Point':
        br1 = bearing_at_point(iwashi, inter)
        br2 = bearing_at_point(main, inter)
        angle = track_angle(br1, br2)
        print(f"  Point at {inter.y:.4f}, {inter.x:.4f} | angle: {angle:.1f} deg | {'JUNCTION' if angle <= 45 else 'CROSSING'}")
    elif inter.geom_type == 'MultiPoint':
        for pt in inter.geoms:
            br1 = bearing_at_point(iwashi, pt)
            br2 = bearing_at_point(main, pt)
            angle = track_angle(br1, br2)
            print(f"  Point at {pt.y:.4f}, {pt.x:.4f} | angle: {angle:.1f} deg | {'JUNCTION' if angle <= 45 else 'CROSSING'}")
    elif inter.geom_type == 'LineString':
        print(f"  OVERLAP: {inter.length:.6f} degrees")
    elif inter.geom_type == 'GeometryCollection':
        for g in inter.geoms:
            if g.geom_type == 'Point':
                br1 = bearing_at_point(iwashi, g)
                br2 = bearing_at_point(main, g)
                angle = track_angle(br1, br2)
                print(f"  Point at {g.y:.4f}, {g.x:.4f} | angle: {angle:.1f} deg | {'JUNCTION' if angle <= 45 else 'CROSSING'}")
            elif g.geom_type == 'LineString':
                print(f"  OVERLAP: {g.length:.6f} degrees")
    else:
        print(f"  Type: {inter.geom_type}")
except Exception as e:
    print(f"  Error: {e}")

print("\n=== Iwashi <-> Loop Line ===")
try:
    inter = iwashi.intersection(loop)
    print(f"  Intersection type: {inter.geom_type}")
    if inter.is_empty:
        print("  EMPTY")
    elif inter.geom_type == 'Point':
        br1 = bearing_at_point(iwashi, inter)
        br2 = bearing_at_point(loop, inter)
        angle = track_angle(br1, br2)
        print(f"  Point at {inter.y:.4f}, {inter.x:.4f} | angle: {angle:.1f} deg | {'JUNCTION' if angle <= 45 else 'CROSSING'}")
    elif inter.geom_type == 'MultiPoint':
        for i, pt in enumerate(inter.geoms):
            br1 = bearing_at_point(iwashi, pt)
            br2 = bearing_at_point(loop, pt)
            angle = track_angle(br1, br2)
            print(f"  Point {i+1} at {pt.y:.4f}, {pt.x:.4f} | angle: {angle:.1f} deg | {'JUNCTION' if angle <= 45 else 'CROSSING'}")
    elif inter.geom_type == 'GeometryCollection':
        for g in inter.geoms:
            if g.geom_type == 'Point':
                br1 = bearing_at_point(iwashi, g)
                br2 = bearing_at_point(loop, g)
                angle = track_angle(br1, br2)
                print(f"  Point at {g.y:.4f}, {g.x:.4f} | angle: {angle:.1f} deg | {'JUNCTION' if angle <= 45 else 'CROSSING'}")
            elif g.geom_type == 'LineString':
                print(f"  OVERLAP: {g.length:.6f} degrees")
    else:
        print(f"  Type: {inter.geom_type}")
except Exception as e:
    print(f"  Error: {e}")

print("\n=== Loop <-> Main Line ===")
try:
    inter = loop.intersection(main)
    print(f"  Intersection type: {inter.geom_type}")
    if inter.is_empty:
        print("  EMPTY")
    elif inter.geom_type == 'Point':
        br1 = bearing_at_point(loop, inter)
        br2 = bearing_at_point(main, inter)
        angle = track_angle(br1, br2)
        print(f"  Point at {inter.y:.4f}, {inter.x:.4f} | angle: {angle:.1f} deg | {'JUNCTION' if angle <= 45 else 'CROSSING'}")
    elif inter.geom_type == 'MultiPoint':
        for i, pt in enumerate(inter.geoms):
            br1 = bearing_at_point(loop, pt)
            br2 = bearing_at_point(main, pt)
            angle = track_angle(br1, br2)
            print(f"  Point {i+1} at {pt.y:.4f}, {pt.x:.4f} | angle: {angle:.1f} deg | {'JUNCTION' if angle <= 45 else 'CROSSING'}")
    elif inter.geom_type == 'GeometryCollection':
        for g in inter.geoms:
            if g.geom_type == 'Point':
                br1 = bearing_at_point(loop, g)
                br2 = bearing_at_point(main, g)
                angle = track_angle(br1, br2)
                print(f"  Point at {g.y:.4f}, {g.x:.4f} | angle: {angle:.1f} deg | {'JUNCTION' if angle <= 45 else 'CROSSING'}")
            elif g.geom_type == 'LineString':
                print(f"  OVERLAP: {g.length:.6f} degrees")
    else:
        print(f"  Type: {inter.geom_type}")
except Exception as e:
    print(f"  Error: {e}")
