import geopandas as gpd
import sys, math, re, numpy as np
from shapely.geometry import Point
from collections import defaultdict

sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load all data
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')

# Find Okami Chuo for reference
chuo_pt = None
for _, r in metro.iterrows():
    if 'Okami Chuo' in str(r.get('name_en', '')):
        chuo_pt = r.geometry
        break

def dk(p1, p2):
    dx = (p1.x - p2.x) * 106.5
    dy = (p1.y - p2.y) * 111.0
    return math.sqrt(dx*dx + dy*dy)

# Test different buffer radii against known catchment_pop values
# Okami Chuo: catchment_pop=189,250, in Chiyoda ward (density=26,773/km2)
# Expected: 189250 / 26773 = 7.07 km2 -> radius = sqrt(7.07/pi) = 1.50 km

# Koi: catchment_pop=17,008, d_center=21.18km
# Need to find which ward Koi is in

# Find ward for each test station
test_stations = [
    ('Okami Chuo', 189250, 'Private'),
    ('Koi', 17008, 'Private'),
    ('Otemachi', 189250, 'Private'),
    ('Hozumi-Oiwake', 141592, 'OR'),
    ('Hozumi-Oiwake', 40275, 'Metro'),
    ('Tedori Chuo', 40307, 'Metro'),
    ('Tobe Kaigan', 25407, 'Metro'),
]

print("=== TESTING CATCHMENT RADIUS ===")
print(f"{'Station':<20s} {'System':<8s} {'Ward':<12s} {'Density':>8s} {'CatchPop':>10s} {'ImpliedArea':>12s} {'ImpliedR':>10s}")

for name, expected_pop, sys_label in test_stations:
    # Find the station geometry
    geom = None
    for _, r in metro.iterrows():
        bn = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(r.get('name_en', '')))
        if bn == name:
            geom = r.geometry
            break
    if geom is None:
        for _, r in priv.iterrows():
            bn = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(r.get('name_en', '')))
            if bn == name:
                geom = r.geometry
                break
    if geom is None:
        for _, r in or_s.iterrows():
            bn = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(r.get('name_en', '')))
            if bn == name:
                geom = r.geometry
                break
    if geom is None:
        print(f"  {name}: geometry not found")
        continue
    
    # Find ward
    ward_name = '?'
    ward_density = 0
    for _, w in wards.iterrows():
        if w.geometry.contains(geom):
            ward_name = w['ward']
            ward_density = w['density_per_km2']
            break
    
    if ward_density > 0:
        implied_area = expected_pop / ward_density
        implied_r = math.sqrt(implied_area / math.pi)
        print(f"  {name:<20s} {sys_label:<8s} {ward_name:<12s} {ward_density:>8.0f} {expected_pop:>10d} {implied_area:>12.3f} {implied_r:>10.3f}")
    else:
        print(f"  {name:<20s} {sys_label:<8s} {ward_name:<12s} {'?':>8s} {expected_pop:>10d} {'?':>12s} {'?':>10s}")

# Also test with buffer intersection
print(f"\n=== BUFFER INTERSECTION TEST (1.5km radius) ===")
# Reproject to a metric CRS for accurate buffer
# Okami is at ~16S latitude, so use UTM zone 57S or just use equatorial projection
# Actually, let's just use the geographic buffer approximation

# For Okami Chuo, create a 1.5km buffer and intersect with wards
chuo_geom = None
for _, r in metro.iterrows():
    if 'Okami Chuo' in str(r.get('name_en', '')):
        chuo_geom = r.geometry
        break

# Create buffer in degrees (1.5km ≈ 0.0135 degrees latitude)
buffer_deg = 1.5 / 111.0  # ~0.0135 degrees
chuo_buffer = chuo_geom.buffer(buffer_deg)

# Intersect with wards
total_pop = 0
for _, w in wards.iterrows():
    if w.geometry.intersects(chuo_buffer):
        intersection = w.geometry.intersection(chuo_buffer)
        # Area in km2 (approximate)
        # Use the ratio of intersection area to ward area
        ward_area = w.geometry.area
        intersect_area = intersection.area
        if ward_area > 0:
            ratio = intersect_area / ward_area
            pop_in_buffer = w['population'] * ratio
            total_pop += pop_in_buffer
            if pop_in_buffer > 100:
                print(f"  Ward {w['ward']}: ratio={ratio:.4f}, pop_in_buffer={pop_in_buffer:,.0f}")

print(f"  Total catchment_pop for Okami Chuo (1.5km buffer): {total_pop:,.0f}")
print(f"  Expected: 189,250")
