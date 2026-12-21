import geopandas as gpd
import numpy as np
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
import sys, os, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# OR STATION GENERATOR
# ============================================================
# Reads OR line geometries, generates station points along them
# with spacing appropriate for 15-car commuter trains.
# Starts from Okami Chuo, radiates outward, stops at ~120km radius.
# Places stations at metro interchange points where OR lines pass
# near existing metro stations.

# --- Read OR lines ---
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\Okami City Netwrok.gpkg'
or_lines = gpd.read_file(or_path, layer='Okami City Netwrok')

# --- Read metro stations (for interchange detection) ---
metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_stations = gpd.read_file(metro_path)

# --- Okami Chuo center point (Shinkansen station #8) ---
okami_chuo = Point(158.2398, -16.7422)

# --- Read Shinkansen stations (for interchange detection) ---
shinkansen_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Harujima Shinkansen Stations Snapped.gpkg'
shinkansen = gpd.read_file(shinkansen_path)

# --- Constants ---
# 15-car commuter train: ~300m long
# Station spacing:
#   Urban (within 15km of Okami Chuo): 2.0-2.5 km
#   Suburban (15-40km): 3.0-4.0 km
#   Rural (40-120km): 5.0-7.0 km
# 1 degree lat ~ 111 km, 1 degree lon at lat -16.7 ~ 106.5 km
# So 1 degree ~ 108.5 km average

MAX_RADIUS_KM = 120.0
MAX_RADIUS_DEG = MAX_RADIUS_KM / 108.5  # ~1.106 degrees

URBAN_RADIUS_KM = 15.0
SUBURBAN_RADIUS_KM = 40.0

URBAN_SPACING_KM = 2.2
SUBURBAN_SPACING_KM = 3.5
RURAL_SPACING_KM = 6.0

INTERCHANGE_THRESHOLD_KM = 0.8  # Place OR station if within 800m of a metro station
INTERCHANGE_THRESHOLD_DEG = INTERCHANGE_THRESHOLD_KM / 108.5

def km_to_deg(km):
    return km / 108.5

def dist_km(pt1, pt2):
    """Approximate distance in km between two lon/lat points."""
    dx = (pt1.x - pt2.x) * 106.5  # lon at lat -16.7
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

def get_spacing(distance_from_chuo_km):
    """Get station spacing based on distance from Okami Chuo."""
    if distance_from_chuo_km < URBAN_RADIUS_KM:
        return URBAN_SPACING_KM
    elif distance_from_chuo_km < SUBURBAN_RADIUS_KM:
        return SUBURBAN_SPACING_KM
    else:
        return RURAL_SPACING_KM

# --- Find points along a line at regular intervals ---
def interpolate_stations(line, line_name, line_idx):
    """Generate station points along a LineString, respecting spacing rules."""
    if line is None or line.is_empty:
        return []
    
    if line.geom_type == 'MultiLineString':
        # Flatten to single LineString
        coords = []
        for part in line.geoms:
            coords.extend(list(part.coords))
        line = LineString(coords)
    
    if line.geom_type != 'LineString':
        return []
    
    coords = list(line.coords)
    if len(coords) < 2:
        return []
    
    stations = []
    
    # For the loop line, handle differently — it's a closed loop
    is_loop = coords[0][0] == coords[-1][0] and coords[0][1] == coords[-1][1]
    
    # Cumulative distance along the line (in degrees)
    cum_dist = [0.0]
    for i in range(1, len(coords)):
        dx = coords[i][0] - coords[i-1][0]
        dy = coords[i][1] - coords[i-1][1]
        d = (dx**2 + dy**2) ** 0.5
        cum_dist.append(cum_dist[-1] + d)
    
    total_length_deg = cum_dist[-1]
    total_length_km = total_length_deg * 108.5
    
    # Determine if this line passes through Okami Chuo area
    min_dist_to_chuo = line.distance(okami_chuo)
    passes_through_chuo = min_dist_to_chuo < km_to_deg(3.0)  # within 3km
    
    # Generate station positions
    # Start from the beginning of the line
    # For lines that pass through Okami Chuo, we want to ensure a station at Okami Chuo
    
    # Strategy: walk along the line, placing stations at the appropriate spacing
    # Also check for metro interchanges at each candidate position
    
    placed_points = []  # (point, distance_along_deg, distance_from_chuo_km)
    
    # Place a station at the start only if within radius
    start_pt = Point(coords[0])
    if dist_km(start_pt, okami_chuo) <= MAX_RADIUS_KM:
        placed_points.append((start_pt, 0.0, dist_km(start_pt, okami_chuo)))
    
    # Walk along the line
    current_dist_deg = 0.0
    while current_dist_deg < total_length_deg:
        # Find distance from Okami Chuo at this point
        pt = line.interpolate(current_dist_deg)
        d_chuo = dist_km(pt, okami_chuo)
        
        # Get spacing based on distance from Chuo
        spacing_km = get_spacing(d_chuo)
        spacing_deg = km_to_deg(spacing_km)
        
        next_dist = current_dist_deg + spacing_deg
        
        if next_dist >= total_length_deg:
            break
        
        pt = line.interpolate(next_dist)
        d_chuo = dist_km(pt, okami_chuo)
        
        # Skip if beyond max radius from Okami Chuo — but keep walking
        if d_chuo > MAX_RADIUS_KM:
            current_dist_deg = next_dist
            continue
        
        # Check if near a metro station (interchange)
        near_metro = None
        for _, mrow in metro_stations.iterrows():
            mpt = mrow.geometry
            if mpt and dist_km(pt, mpt) < INTERCHANGE_THRESHOLD_KM:
                near_metro = (str(mrow.get('name_en', '')).strip(), str(mrow.get('line_code', '')).strip())
                break
        
        # Check if near a Shinkansen station
        near_shinkansen = None
        for _, srow in shinkansen.iterrows():
            spt = srow.geometry
            if spt and dist_km(pt, spt) < INTERCHANGE_THRESHOLD_KM:
                near_shinkansen = str(srow.get('Name', '')).strip()
                break
        
        placed_points.append((pt, next_dist, d_chuo))
        current_dist_deg = next_dist
    
    # Always place a station at the end
    end_pt = Point(coords[-1])
    if dist_km(end_pt, okami_chuo) <= MAX_RADIUS_KM:
        # Check if it's not too close to the last placed station
        if placed_points:
            last_pt = placed_points[-1][0]
            if dist_km(last_pt, end_pt) > 1.0:  # at least 1km apart
                placed_points.append((end_pt, total_length_deg, dist_km(end_pt, okami_chuo)))
    
    # Snap stations to nearby metro stations if within threshold
    snapped = []
    for pt, dist_along, d_chuo in placed_points:
        for _, mrow in metro_stations.iterrows():
            mpt = mrow.geometry
            if mpt and dist_km(pt, mpt) < INTERCHANGE_THRESHOLD_KM:
                pt = mpt  # snap to exact metro station location
                break
        
        # Also check Shinkansen
        for _, srow in shinkansen.iterrows():
            spt = srow.geometry
            if spt and dist_km(pt, spt) < INTERCHANGE_THRESHOLD_KM:
                pt = spt
                break
        
        snapped.append((pt, dist_along, d_chuo))
    
    return snapped

# --- Generate stations for each line ---
all_stations = []
station_id = 1

for idx, row in or_lines.iterrows():
    line_name = str(row.get('Line Name', '')).strip()
    geom = row.geometry
    
    stations = interpolate_stations(geom, line_name, idx)
    
    # Assign sequence numbers along the line
    for seq, (pt, dist_along, d_chuo) in enumerate(stations, start=1):
        # Find nearby metro interchanges
        metro_ic = []
        for _, mrow in metro_stations.iterrows():
            mpt = mrow.geometry
            if mpt and dist_km(pt, mpt) < INTERCHANGE_THRESHOLD_KM:
                mname = str(mrow.get('name_en', '')).strip()
                mlc = str(mrow.get('line_code', '')).strip()
                mseq = int(mrow.get('sequence', 0))
                metro_ic.append(f"{mlc}{mseq:02d} {mname}")
        
        # Find nearby Shinkansen
        shinkansen_ic = []
        for _, srow in shinkansen.iterrows():
            spt = srow.geometry
            if spt and dist_km(pt, spt) < INTERCHANGE_THRESHOLD_KM:
                sname = str(srow.get('Name', '')).strip()
                shinkansen_ic.append(sname)
        
        all_stations.append({
            'station_id': station_id,
            'line_name': line_name,
            'sequence': seq,
            'geometry': pt,
            'dist_from_chuo_km': round(d_chuo, 1),
            'metro_interchange': '; '.join(metro_ic) if metro_ic else '',
            'shinkansen_interchange': '; '.join(shinkansen_ic) if shinkansen_ic else '',
        })
        station_id += 1
    
    print(f"  {line_name}: {len(stations)} stations")

# --- Create GeoDataFrame ---
stations_gdf = gpd.GeoDataFrame(all_stations, geometry='geometry', crs='EPSG:4326')

print(f"\nTotal OR stations: {len(stations_gdf)}")
print(f"Stations with metro interchange: {len(stations_gdf[stations_gdf['metro_interchange'] != ''])}")
print(f"Stations with Shinkansen interchange: {len(stations_gdf[stations_gdf['shinkansen_interchange'] != ''])}")

# --- Print interchange summary ---
print("\n=== INTERCHANGE STATIONS ===")
for _, srow in stations_gdf.iterrows():
    if srow['metro_interchange'] or srow['shinkansen_interchange']:
        print(f"  {srow['line_name']:30s} s{srow['sequence']:02d}  ({srow['geometry'].x:.4f}, {srow['geometry'].y:.4f})  d={srow['dist_from_chuo_km']:.1f}km  Metro: {srow['metro_interchange']}  Shinkansen: {srow['shinkansen_interchange']}")

# --- Save to GeoPackage ---
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations.gpkg'

# Write using geopandas
stations_gdf.to_file(output_path, layer='OR Stations', driver='GPKG')
print(f"\nSaved to: {output_path}")
print(f"  {len(stations_gdf)} stations, {len(stations_gdf['line_name'].unique())} lines")
