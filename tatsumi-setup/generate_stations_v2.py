import geopandas as gpd
from shapely.geometry import LineString, Point
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# Load original (unsmoothed) private lines
rail_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg'
rails = gpd.read_file(rail_path, layer='01_OKAMI PRIVATE RAILWAYS')

# Load peaks (mountains)
peaks_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\PEAKS NOT STALE.gpkg'
peaks = gpd.read_file(peaks_path)

print("=== PEAKS DATA ===")
print(f"  Columns: {list(peaks.columns)}")
print(f"  Features: {len(peaks)}")
for _, row in peaks.head(10).iterrows():
    for col in peaks.columns:
        if col != 'geometry':
            print(f"    {col}: {row[col]}")
    print()

# Load OR stations
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

# Load Metro stations
metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_stations = gpd.read_file(metro_path)

# Load wards
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

def line_length_km(coords):
    total = 0
    for i in range(len(coords)-1):
        dx = (coords[i+1][0] - coords[i][0]) * 106.5
        dy = (coords[i+1][1] - coords[i][1]) * 111.0
        total += math.sqrt(dx**2 + dy**2)
    return total

def point_at_distance(coords, target_km):
    """Get a point at a specific distance along the line."""
    accumulated = 0
    for i in range(len(coords)-1):
        dx = (coords[i+1][0] - coords[i][0]) * 106.5
        dy = (coords[i+1][1] - coords[i][1]) * 111.0
        seg_len = math.sqrt(dx**2 + dy**2)
        if accumulated + seg_len >= target_km:
            t = (target_km - accumulated) / seg_len if seg_len > 0 else 0
            x = coords[i][0] + t * (coords[i+1][0] - coords[i][0])
            y = coords[i][1] + t * (coords[i+1][1] - coords[i][1])
            return Point(x, y)
        accumulated += seg_len
    return Point(coords[-1][0], coords[-1][1])

# Check if a point is near a mountain peak
def is_near_mountain(pt, peaks_gdf, threshold_km=2.0):
    """Check if point is within threshold of a mountain peak."""
    for _, prow in peaks_gdf.iterrows():
        d = dist_km(pt, prow.geometry)
        if d < threshold_km:
            # Get elevation if available
            elev = None
            for col in peaks_gdf.columns:
                if col != 'geometry' and 'elev' in col.lower():
                    elev = prow[col]
                elif col != 'geometry' and 'height' in col.lower():
                    elev = prow[col]
                elif col != 'geometry' and 'name' in col.lower():
                    name = str(prow[col]).strip()
            return True, d, elev
    return False, 999, None

# Also check: is the point in a mountainous area by checking if it's inside
# any peak buffer area? Or check if there are peaks within 2km
print("\n=== MOUNTAIN CHECK ALONG LINES ===\n")

# Show peak distribution
print(f"  Total peaks: {len(peaks)}")
peak_xs = [p.geometry.x for _, p in peaks.iterrows()]
peak_ys = [p.geometry.y for _, p in peaks.iterrows()]
print(f"  Peak X range: {min(peak_xs):.4f} to {max(peak_xs):.4f}")
print(f"  Peak Y range: {min(peak_ys):.4f} to {max(peak_ys):.4f}")

# For each line, check how many peaks are near the line
for idx, row in rails.iterrows():
    name = str(row.get('line_name', '')).strip()
    geom = row.geometry
    coords = list(geom.coords)
    total_km = line_length_km(coords)
    
    # Check peaks within 3km of the line
    near_peaks = []
    for _, prow in peaks.iterrows():
        d = geom.distance(prow.geometry)
        # Convert to km (rough)
        d_km = d * 111.0  # rough conversion
        if d_km < 5:
            near_peaks.append((d_km, prow.geometry))
    
    if near_peaks:
        near_peaks.sort()
        print(f"  {name:45s}  {total_km:.1f}km  peaks within 5km: {len(near_peaks)}")
        for d, p in near_peaks[:5]:
            print(f"    peak at ({p.x:.4f}, {p.y:.4f})  ~{d:.1f}km from line")
    else:
        print(f"  {name:45s}  {total_km:.1f}km  no peaks nearby")

# Now generate stations on original lines, skipping mountain areas
print("\n=== STATION GENERATION (original lines, skip mountains) ===\n")

okami_chuo_pt = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo_pt = row.geometry
        break

all_stations = []
station_id = 1

for idx, row in rails.iterrows():
    name = str(row.get('line_name', '')).strip()
    geom = row.geometry
    coords = list(geom.coords)
    total_km = line_length_km(coords)
    
    # Skip very short connectors
    if total_km < 3:
        print(f"  {name:45s}  SKIP (connector)")
        continue
    
    # Generate stations at commuter spacing
    stations_on_line = []
    accumulated = 0
    
    # First station at start
    start_pt = Point(coords[0])
    stations_on_line.append((0.0, start_pt))
    
    while accumulated < total_km:
        # Determine spacing
        cur_pt = point_at_distance(coords, accumulated)
        d_center = dist_km(cur_pt, okami_chuo_pt) if okami_chuo_pt else 0
        
        if d_center < 10:
            spacing = 1.5
        elif d_center < 20:
            spacing = 2.0
        elif d_center < 40:
            spacing = 2.5
        else:
            spacing = 3.0
        
        next_dist = accumulated + spacing
        
        if next_dist >= total_km:
            break
        
        next_pt = point_at_distance(coords, next_dist)
        
        # Check if near mountain
        is_mtn, mtn_d, mtn_elev = is_near_mountain(next_pt, peaks, threshold_km=1.5)
        
        if is_mtn:
            # Skip this station — it's in a mountain/tunnel area
            # But keep advancing
            accumulated = next_dist
            continue
        
        # Check distance from last station
        last_d, last_pt = stations_on_line[-1]
        d = dist_km(next_pt, last_pt)
        if d > 0.8:
            stations_on_line.append((next_dist, next_pt))
        
        accumulated = next_dist
    
    # Add end point
    end_pt = Point(coords[-1])
    last_d, last_pt = stations_on_line[-1]
    d = dist_km(end_pt, last_pt)
    if d > 0.5:
        stations_on_line.append((total_km, end_pt))
    
    # Check hubs for each station
    print(f"  {name:45s}  {total_km:.1f}km  {len(stations_on_line)} stations")
    
    for i, (dist_along, spt) in enumerate(stations_on_line):
        # Nearest OR
        min_or_d = 999
        nearest_or = None
        for _, orow in or_stations.iterrows():
            d = dist_km(spt, orow.geometry)
            if d < min_or_d:
                min_or_d = d
                nearest_or = orow
        
        # Nearest Metro
        min_metro_d = 999
        nearest_metro = None
        for _, mrow in metro_stations.iterrows():
            d = dist_km(spt, mrow.geometry)
            if d < min_metro_d:
                min_metro_d = d
                nearest_metro = mrow
        
        # Ward
        ward_name = ''
        for _, wrow in wards.iterrows():
            if wrow.geometry.contains(spt):
                ward_name = str(wrow.get('ward', '')).strip()
                break
        
        is_hub = min_or_d < 0.5 or min_metro_d < 0.5
        hub_info = ''
        if min_or_d < 0.5:
            or_name = str(nearest_or.get('name_en', '')).strip()
            or_line = str(nearest_or.get('line_name', '')).strip()
            hub_info += f"OR: {or_name} ({or_line}) {min_or_d:.2f}km; "
        if min_metro_d < 0.5:
            metro_name = str(nearest_metro.get('name_en', '')).strip()
            metro_id = str(nearest_metro.get('station_id', '')).strip()
            hub_info += f"Metro: {metro_id} {metro_name} {min_metro_d:.2f}km"
        
        d_center = dist_km(spt, okami_chuo_pt) if okami_chuo_pt else 0
        
        all_stations.append({
            'station_id': station_id,
            'line_name': name,
            'sequence': i + 1,
            'dist_from_chuo_km': round(d_center, 1),
            'dist_along_line_km': round(dist_along, 1),
            'is_hub': is_hub,
            'hub_info': hub_info if hub_info else None,
            'or_interchange': str(nearest_or.get('name_en', '')).strip() if min_or_d < 0.5 else None,
            'or_line': str(nearest_or.get('line_name', '')).strip() if min_or_d < 0.5 else None,
            'metro_interchange': str(nearest_metro.get('name_en', '')).strip() if min_metro_d < 0.5 else None,
            'metro_id': str(nearest_metro.get('station_id', '')).strip() if min_metro_d < 0.5 else None,
            'ward': ward_name if ward_name else None,
            'name_en': '',
            'name_jp': '',
            'geometry': spt
        })
        station_id += 1
        
        if is_hub:
            print(f"    s{i+1:02d}  HUB  d={d_center:.1f}km  {hub_info}")
    
    print()

# Save
stations_gdf = gpd.GeoDataFrame(all_stations, crs='EPSG:4326')
out_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations_gdf.to_file(out_path, layer='Private Railways Stations', driver='GPKG')

print(f"=== SUMMARY ===")
print(f"  Total stations: {len(all_stations)}")
print(f"  Hub stations: {sum(1 for s in all_stations if s['is_hub'])}")
print(f"  Saved to: {out_path}")
