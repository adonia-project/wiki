import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Get all OR station positions in Okami area (roughly within 20km of Okami Chuo)
okami_chuo = None
for _, row in stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

def dist_km_pt(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Get all stations within 25km of Okami Chuo
print("=== OR STATIONS WITHIN 25KM OF OKAMI CHUO ===\n")
okami_area = []
for _, row in stations.iterrows():
    d = dist_km_pt(row.geometry, okami_chuo)
    if d <= 25:
        name = str(row.get('name_en', '')).strip()
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        okami_area.append((d, line, seq, name, row.geometry))

okami_area.sort()
for d, line, seq, name, pt in okami_area:
    print(f"  {d:5.1f}km  {line:40s} s{seq:02d}  {name:25s}  ({pt.x:.4f}, {pt.y:.4f})")

# Get the bounds of all OR stations in the Okami area
print(f"\n=== SPATIAL EXTENT OF OR COVERAGE IN OKAMI ===\n")
xs = [pt.x for _, _, _, _, pt in okami_area]
ys = [pt.y for _, _, _, _, pt in okami_area]
print(f"  X range: {min(xs):.4f} to {max(xs):.4f}  (width: {(max(xs)-min(xs))*106.5:.1f}km)")
print(f"  Y range: {min(ys):.4f} to {max(ys):.4f}  (height: {(max(ys)-min(ys))*111.0:.1f}km)")

# Find gaps: areas within the city that are far from any OR station
# Divide the Okami area into a grid and check distance to nearest station
print(f"\n=== COVERAGE GAPS (areas >3km from nearest OR station) ===\n")

# Grid of points covering the Okami area
x_min, x_max = min(xs) - 0.02, max(xs) + 0.02
y_min, y_max = min(ys) - 0.02, max(ys) + 0.02
grid_step = 0.005  # ~500m grid

gaps = []
y = y_min
while y <= y_max:
    x = x_min
    while x <= x_max:
        pt = type(okami_chuo)(x, y)
        min_d = 999
        for _, _, _, _, spt in okami_area:
            d = dist_km_pt(pt, spt)
            if d < min_d:
                min_d = d
        if min_d > 3.0:  # more than 3km from any station
            gaps.append((x, y, min_d))
        x += grid_step
    y += grid_step

# Cluster gaps into areas
print(f"  Found {len(gaps)} grid points >3km from nearest OR station")
if gaps:
    # Find the largest gaps
    gaps.sort(key=lambda g: g[2], reverse=True)
    print(f"\n  LARGEST GAPS (top 20):")
    for x, y, d in gaps[:20]:
        # Check if near any existing station
        print(f"    ({x:.4f}, {y:.4f})  nearest OR station: {d:.1f}km")

# Also check: what lines exist in the Okami area?
print(f"\n=== OR LINES IN OKAMI AREA ===\n")
lines_in_area = set()
for d, line, seq, name, pt in okami_area:
    lines_in_area.add(line)
for line in sorted(lines_in_area):
    count = sum(1 for d, l, s, n, p in okami_area if l == line)
    print(f"  {line:40s}  {count} stations")

# Also check: what's the Okami ward coverage?
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)
print(f"\n=== OKAMI WARDS WITHOUT OR STATIONS ===\n")
for _, wrow in wards.iterrows():
    ward_name = str(wrow.get('ward', '')).strip()
    ward_geom = wrow.geometry
    has_station = False
    for _, _, _, _, spt in okami_area:
        if ward_geom.contains(spt):
            has_station = True
            break
    if not has_station:
        cx, cy = ward_geom.centroid.x, ward_geom.centroid.y
        # Find nearest OR station
        min_d = 999
        for _, _, _, _, spt in okami_area:
            d = dist_km_pt(spt, type(spt)(cx, cy))
            if d < min_d:
                min_d = d
        print(f"  {ward_name:20s}  nearest OR: {min_d:.1f}km  centroid: ({cx:.4f}, {cy:.4f})")
