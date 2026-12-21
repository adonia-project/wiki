import geopandas as gpd
from shapely.geometry import LineString, Point
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# Load smoothed lines
rail_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS SMOOTHED.gpkg'
rails = gpd.read_file(rail_path, layer='Private Railways Smoothed')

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

def point_along_line(coords, fraction):
    """Get a point at a fraction (0-1) along the line."""
    total_len = 0
    seg_lens = []
    for i in range(len(coords)-1):
        dx = (coords[i+1][0] - coords[i][0]) * 106.5
        dy = (coords[i+1][1] - coords[i][1]) * 111.0
        seg_lens.append(math.sqrt(dx**2 + dy**2))
        total_len += seg_lens[-1]
    
    target = fraction * total_len
    accumulated = 0
    for i, seg in enumerate(seg_lens):
        if accumulated + seg >= target:
            t = (target - accumulated) / seg if seg > 0 else 0
            x = coords[i][0] + t * (coords[i+1][0] - coords[i][0])
            y = coords[i][1] + t * (coords[i+1][1] - coords[i][1])
            return Point(x, y), total_len
        accumulated += seg
    return Point(coords[-1][0], coords[-1][1]), total_len

# For each line, generate stations at commuter rail spacing
# Urban: 1.5-2.0km, Suburban: 2.5-3.5km
# Determine if a station is urban or suburban based on distance from Okami Chuo

okami_chuo_pt = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo_pt = row.geometry
        break

print("=== STATION GENERATION ===\n")
all_stations = []
station_id = 1

for idx, row in rails.iterrows():
    name = str(row.get('line_name', '')).strip()
    geom = row.geometry
    coords = list(geom.coords)
    total_km = line_length_km(coords)
    
    # Skip very short connectors (< 3km)
    if total_km < 3:
        print(f"  {name:45s}  SKIP (connector, {total_km:.1f}km)")
        continue
    
    # Determine spacing: urban within 15km of Okami Chuo, suburban beyond
    # Generate stations along the line
    stations_on_line = []
    
    # Start with the first point (terminus)
    stations_on_line.append(Point(coords[0]))
    
    # Walk along the line placing stations
    accumulated = 0
    for i in range(len(coords)-1):
        seg_start = coords[i]
        seg_end = coords[i+1]
        dx = (seg_end[0] - seg_start[0]) * 106.5
        dy = (seg_end[1] - seg_start[1]) * 111.0
        seg_len = math.sqrt(dx**2 + dy**2)
        
        # Determine spacing based on distance from center
        # Check current position distance from Okami Chuo
        cur_pt = Point(seg_start[0], seg_start[1])
        d_from_center = dist_km(cur_pt, okami_chuo_pt) if okami_chuo_pt else 0
        
        if d_from_center < 10:
            spacing = 1.5  # urban: 1.5km
        elif d_from_center < 20:
            spacing = 2.0  # inner suburban: 2.0km
        elif d_from_center < 40:
            spacing = 2.5  # suburban: 2.5km
        else:
            spacing = 3.0  # outer suburban: 3.0km
        
        # Place stations along this segment
        while accumulated + spacing < total_km:
            accumulated += spacing
            pt, _ = point_along_line(coords, accumulated / total_km)
            
            # Check spacing from last station
            last_pt = stations_on_line[-1]
            d = dist_km(pt, last_pt)
            if d > 0.8:  # At least 800m from last station
                stations_on_line.append(pt)
                # Update distance from center for next spacing
                d_from_center = dist_km(pt, okami_chuo_pt)
                if d_from_center < 10:
                    spacing = 1.5
                elif d_from_center < 20:
                    spacing = 2.0
                elif d_from_center < 40:
                    spacing = 2.5
                else:
                    spacing = 3.0
    
    # Add last point if not already there
    last_pt = stations_on_line[-1]
    end_pt = Point(coords[-1])
    if dist_km(last_pt, end_pt) > 0.5:
        stations_on_line.append(end_pt)
    
    # Check for hub connections (OR and Metro stations within 500m)
    print(f"  {name:45s}  {total_km:.1f}km  {len(stations_on_line)} stations")
    
    for i, spt in enumerate(stations_on_line):
        # Find nearest OR station
        min_or_d = 999
        nearest_or = None
        for _, orow in or_stations.iterrows():
            d = dist_km(spt, orow.geometry)
            if d < min_or_d:
                min_or_d = d
                nearest_or = orow
        
        # Find nearest Metro station
        min_metro_d = 999
        nearest_metro = None
        for _, mrow in metro_stations.iterrows():
            d = dist_km(spt, mrow.geometry)
            if d < min_metro_d:
                min_metro_d = d
                nearest_metro = mrow
        
        # Find ward
        ward_name = ''
        for _, wrow in wards.iterrows():
            if wrow.geometry.contains(spt):
                ward_name = str(wrow.get('ward', '')).strip()
                break
        
        # Determine if hub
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
        
        # Distance from Okami Chuo
        d_center = dist_km(spt, okami_chuo_pt) if okami_chuo_pt else 0
        
        all_stations.append({
            'station_id': station_id,
            'line_name': name,
            'sequence': i + 1,
            'dist_from_chuo_km': round(d_center, 1),
            'is_hub': is_hub,
            'hub_info': hub_info if hub_info else None,
            'or_interchange': str(nearest_or.get('name_en', '')).strip() if min_or_d < 0.5 else None,
            'or_line': str(nearest_or.get('line_name', '')).strip() if min_or_d < 0.5 else None,
            'metro_interchange': str(nearest_metro.get('name_en', '')).strip() if min_metro_d < 0.5 else None,
            'metro_id': str(nearest_metro.get('station_id', '')).strip() if min_metro_d < 0.5 else None,
            'ward': ward_name if ward_name else None,
            'name_en': '',  # To be filled later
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
print(f"  Total stations generated: {len(all_stations)}")
print(f"  Hub stations: {sum(1 for s in all_stations if s['is_hub'])}")
print(f"  Saved to: {out_path}")

# Print hub summary
print(f"\n=== HUB STATIONS (private ↔ OR/Metro) ===\n")
for s in all_stations:
    if s['is_hub']:
        print(f"  {s['line_name']:45s}  s{s['sequence']:02d}  d={s['dist_from_chuo_km']:.1f}km  {s['hub_info']}")
