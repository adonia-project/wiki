"""Analyze SVG coordinate system and polygon structure."""
import xml.etree.ElementTree as ET
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

tree = ET.parse('B:/02_GIT CONNECTED/wiki/prefectures_original.svg')
root = tree.getroot()

ns = '{http://www.w3.org/2000/svg}'

# Get viewBox
vb = root.get('viewBox', 'none')
w = root.get('width', 'none')
h = root.get('height', 'none')
print(f'Width: {w}, Height: {h}')
print(f'ViewBox: {vb}')

# Get bounding box of all polygons
all_x = []
all_y = []
polygons = []
for elem in root.iter():
    tag = elem.tag.replace(ns, '')
    if tag == 'polygon':
        points = elem.get('points', '')
        poly_pts = []
        for pair in points.strip().split():
            parts = pair.split(',')
            if len(parts) == 2:
                x, y = float(parts[0]), float(parts[1])
                poly_pts.append((x, y))
                all_x.append(x)
                all_y.append(y)
        polygons.append(poly_pts)

print(f'Min X: {min(all_x):.2f}, Max X: {max(all_x):.2f}')
print(f'Min Y: {min(all_y):.2f}, Max Y: {max(all_y):.2f}')
print(f'Total polygons: {len(polygons)}')

# Show first few polygons
for i, pts in enumerate(polygons[:5]):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    print(f'Polygon {i}: {len(pts)} pts, x=[{min(xs):.1f},{max(xs):.1f}], y=[{min(ys):.1f},{max(ys):.1f}]')

# The map bounds from Module:Location map/data/Okaiken:
# top = -11.0 (northernmost latitude)
# bottom = -27.5 (southernmost latitude)
# left = 155.5 (westernmost longitude)
# right = 173.0 (easternmost longitude)
# SVG viewBox: 0 0 2002.689 1782.483

# So the mapping is:
# longitude 155.5 -> x=0, longitude 173.0 -> x=2002.689
# latitude -11.0 -> y=0 (top), latitude -27.5 -> y=1782.483 (bottom)

# But wait - the SVG might have a different mapping. Let me check.
# The SVG viewBox is 0 0 2002.689 1782.483
# The polygon data has min_x and max_x within this range

# Let me compute the centroid of each polygon and map it to lat/lon
# to identify which prefecture each polygon belongs to

print("\n=== Polygon centroids (mapped to lat/lon) ===")
svg_width = 2002.689
svg_height = 1782.483
map_left = 155.5
map_right = 173.0
map_top = -11.0
map_bottom = -27.5

# Try the mapping: x -> longitude, y -> latitude
# longitude = map_left + (x / svg_width) * (map_right - map_left)
# latitude = map_top + (y / svg_height) * (map_bottom - map_top)

for i, pts in enumerate(polygons):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    lon = map_left + (cx / svg_width) * (map_right - map_left)
    lat = map_top + (cy / svg_height) * (map_bottom - map_top)
    print(f'Polygon {i}: centroid=({cx:.1f},{cy:.1f}) -> lat={lat:.3f}, lon={lon:.3f}')
