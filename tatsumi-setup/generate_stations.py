import geopandas as gpd
import json, sys, math
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points, unary_union
sys.stdout.reconfigure(encoding='utf-8')

lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

lines = gpd.read_file(lines_path)
stations = gpd.read_file(stations_path)
wards = gpd.read_file(wards_path)

# Normalize line codes in stations
stations['line_code'] = stations['line_code'].astype(str).str.strip().replace({'Ⅰ': 'I'})

# Map GIS letter codes to station line codes
# GIS uses: M, T, C, A, S, N, H, B, I, K, G, D, P
# Station data uses: M, Z, T, C, A, S, N, H, B, I, K, (no G, uses T for Tedorigawa)
# Z = Tozai (GIS letter code T), T = Tedorigawa (GIS letter code G)
gis_to_station = {
    'M': 'M',  # Miyoshi
    'T': 'Z',  # Tozai (GIS T → station Z)
    'C': 'C',  # Chuo
    'A': 'A',  # Asahi
    'S': 'S',  # Shitayanagi
    'N': 'N',  # Nagata
    'H': 'H',  # Hitotsubashi
    'B': 'B',  # Nanboku
    'I': 'I',  # Imaichi
    'K': 'K',  # Tokuyama
    'G': 'T',  # Tedorigawa (GIS G → station T)
    'D': 'D',  # Tokushige
    'P': 'P',  # Port Town
}

# Lines that need new stations
# C: 1 station, S: 4, I: 4, N: 0, H: 0, D: 0, P: 0
# Also check K for gaps (16 stations, 26 km)

def get_ward_for_point(point, wards_gdf):
    """Find which ward a point is in"""
    for _, row in wards_gdf.iterrows():
        if point.within(row.geometry) or point.intersects(row.geometry):
            return row['ward']
    return 'Unknown'

def haversine_km(lon1, lat1, lon2, lat2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

def generate_stations_along_line(line_geom, spacing_km, existing_points=None, line_letter=''):
    """Generate station points along a line at regular intervals"""
    total_length = line_geom.length  # in degrees (approx)
    # Convert spacing to degrees (1 km ≈ 0.009 degrees at 16° latitude)
    spacing_deg = spacing_km * 0.009

    # Generate points at regular intervals
    distances = []
    d = 0
    while d < total_length:
        distances.append(d)
        d += spacing_deg

    # Add the end point
    if total_length - distances[-1] > spacing_deg * 0.3:
        distances.append(total_length)

    new_points = []
    for dist in distances:
        pt = line_geom.interpolate(dist)
        # Check if this is too close to an existing station
        if existing_points:
            too_close = False
            for ep in existing_points:
                if haversine_km(pt.x, pt.y, ep.x, ep.y) < 0.3:  # 300m minimum
                    too_close = True
                    break
            if too_close:
                continue
        new_points.append(pt)

    return new_points

# Process each line
all_new_stations = []
station_counter = 1

print("=== GENERATING NEW STATIONS ===\n")

for _, line_row in lines.iterrows():
    gis_letter = str(line_row['letter code']).strip()
    station_letter = gis_to_station.get(gis_letter, gis_letter)
    line_name = line_row['Name']
    line_geom = line_row.geometry
    line_length_km = line_row['length_km']

    # Get existing stations for this line
    existing = stations[stations['line_code'] == station_letter]
    existing_pts = [row.geometry for _, row in existing.iterrows() if row.geometry is not None]

    # Determine spacing
    # Urban core: 1.0 km, suburban: 1.5 km, outer: 2.0 km
    if line_length_km < 20:
        spacing = 1.0  # short urban line
    elif line_length_km < 40:
        spacing = 1.1  # medium line
    else:
        spacing = 1.2  # long line

    # Target station count
    target_count = int(line_length_km / spacing)
    current_count = len(existing)
    needed = target_count - current_count

    if needed <= 0:
        print(f"  {station_letter} ({line_name}): {current_count} stations, {line_length_km:.1f} km — OK")
        continue

    print(f"  {station_letter} ({line_name}): {current_count} stations, {line_length_km:.1f} km, need ~{needed} more (spacing {spacing} km)")

    # Generate new stations
    new_pts = generate_stations_along_line(line_geom, spacing, existing_pts, station_letter)

    for pt in new_pts:
        ward = get_ward_for_point(pt, wards)
        sid = f"NEW-{station_letter}{station_counter:03d}"
        all_new_stations.append({
            'station_id': sid,
            'name_en': f'(unnamed)',
            'name_jp': '',
            'line_code': station_letter,
            'sequence': None,
            'ward': ward,
            'geometry': pt
        })
        station_counter += 1

    print(f"    Generated {len(new_pts)} new stations")

print(f"\nTotal new stations: {len(all_new_stations)}")
print(f"Total existing stations: {len(stations)}")
print(f"Combined total: {len(stations) + len(all_new_stations)}")

# Detect hub stations (intersections)
print("\n=== HUB DETECTION ===")
# For each pair of lines, find where they come within 500m of each other
line_geoms = {}
for _, row in lines.iterrows():
    gis_letter = str(row['letter code']).strip()
    station_letter = gis_to_station.get(gis_letter, gis_letter)
    line_geoms[station_letter] = (row['Name'], row.geometry)

hub_count = 0
line_keys = list(line_geoms.keys())
for i in range(len(line_keys)):
    for j in range(i+1, len(line_keys)):
        k1, k2 = line_keys[i], line_keys[j]
        name1, geom1 = line_geoms[k1]
        name2, geom2 = line_geoms[k2]

        # Check if lines intersect or come close
        if geom1.intersects(geom2):
            intersection = geom1.intersection(geom2)
            if intersection.geom_type == 'Point':
                hub_count += 1
                ward = get_ward_for_point(intersection, wards)
                print(f"  HUB: {name1} × {name2} at ({intersection.x:.4f}, {intersection.y:.4f}) — {ward}")
            elif intersection.geom_type == 'MultiPoint':
                for pt in intersection.geoms:
                    hub_count += 1
                    ward = get_ward_for_point(pt, wards)
                    print(f"  HUB: {name1} × {name2} at ({pt.x:.4f}, {pt.y:.4f}) — {ward}")
        elif geom1.distance(geom2) < 0.005:  # within ~500m
            # Find nearest points
            p1, p2 = nearest_points(geom1, geom2)
            mid = Point((p1.x + p2.x)/2, (p1.y + p2.y)/2)
            hub_count += 1
            ward = get_ward_for_point(mid, wards)
            dist_m = haversine_km(p1.x, p1.y, p2.x, p2.y) * 1000
            print(f"  HUB (near): {name1} × {name2} at ({mid.x:.4f}, {mid.y:.4f}) — {ward} ({dist_m:.0f}m apart)")

print(f"\nTotal hubs detected: {hub_count}")

# Save new stations to a separate file first (don't overwrite existing yet)
if all_new_stations:
    new_gdf = gpd.GeoDataFrame(all_new_stations, crs='EPSG:4326')
    new_path = stations_path.replace('.gpkg', '_NEW.gpkg')
    new_gdf.to_file(new_path, driver='GPKG')
    print(f"\nNew stations saved to: {new_path}")
    print("Review in QGIS before merging with existing stations.")
