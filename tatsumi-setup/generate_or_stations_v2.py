import geopandas as gpd
import numpy as np
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
from collections import defaultdict
import sys, os
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# OR STATION GENERATOR v2
# - Places stations at OR-to-OR interchange hubs
# - Places stations at metro interchanges
# - Places stations at Shinkansen interchanges
# - Proper spacing for 15-car commuter trains
# - 120km radius from Okami Chuo
# - Deduplicates stations that are too close
# ============================================================

# --- Read OR lines ---
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\Okami City Netwrok.gpkg'
or_lines = gpd.read_file(or_path, layer='Okami City Netwrok')

# --- Read metro stations ---
metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_stations = gpd.read_file(metro_path)

# --- Read Shinkansen stations ---
shinkansen_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Harujima Shinkansen Stations Snapped.gpkg'
shinkansen = gpd.read_file(shinkansen_path)

# --- Okami Chuo ---
okami_chuo = Point(158.2398, -16.7422)

# --- Constants ---
MAX_RADIUS_KM = 120.0
URBAN_RADIUS_KM = 15.0
SUBURBAN_RADIUS_KM = 40.0
URBAN_SPACING_KM = 2.2
SUBURBAN_SPACING_KM = 3.5
RURAL_SPACING_KM = 6.0

INTERCHANGE_THRESHOLD_KM = 0.8    # Place station if OR line passes within 800m of metro/shinkansen
OR_INTERCHANGE_THRESHOLD_KM = 1.0  # OR-to-OR interchange threshold
MIN_STATION_SPACING_KM = 1.5       # Don't place stations closer than this on the same line

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

def km_to_deg(km):
    return km / 108.5

def get_spacing(distance_from_chuo_km):
    if distance_from_chuo_km < URBAN_RADIUS_KM:
        return URBAN_SPACING_KM
    elif distance_from_chuo_km < SUBURBAN_RADIUS_KM:
        return SUBURBAN_SPACING_KM
    else:
        return RURAL_SPACING_KM

# ============================================================
# STEP 1: Find all OR-to-OR interchange points
# ============================================================
print("=== FINDING OR-TO-OR INTERCHANGE HUBS ===\n")

or_hubs = []  # (point, [line_names], distance_from_chuo)

for i in range(len(or_lines)):
    for j in range(i+1, len(or_lines)):
        row1 = or_lines.iloc[i]
        row2 = or_lines.iloc[j]
        name1 = str(row1.get('Line Name', '')).strip()
        name2 = str(row2.get('Line Name', '')).strip()
        geom1 = row1.geometry
        geom2 = row2.geometry
        if geom1 is None or geom2 is None:
            continue
        
        dist = geom1.distance(geom2) * 108.5
        if dist < OR_INTERCHANGE_THRESHOLD_KM:
            pt1, pt2 = nearest_points(geom1, geom2)
            mid = Point((pt1.x + pt2.x) / 2, (pt1.y + pt2.y) / 2)
            d_chuo = dist_km(mid, okami_chuo)
            if d_chuo <= MAX_RADIUS_KM:
                # Check if this hub is already found (nearby)
                existing = False
                for h in or_hubs:
                    if dist_km(mid, h[0]) < 0.5:
                        h[1].add(name2)
                        existing = True
                        break
                if not existing:
                    hub = (mid, {name1, name2}, d_chuo)
                    or_hubs.append(hub)
                    print(f"  Hub at ({mid.x:.4f},{mid.y:.4f}) d={d_chuo:.1f}km  lines: {name1}, {name2}")

print(f"\nTotal OR hubs: {len(or_hubs)}")

# ============================================================
# STEP 2: Find all metro and Shinkansen interchange points along OR lines
# ============================================================
print("\n=== FINDING METRO/SHINKANSEN INTERCHANGE POINTS ===\n")

# For each OR line, find points where it passes near a metro or Shinkansen station
metro_ic_points = []  # (point, line_name, metro_info, shinkansen_info, d_chuo)

for idx, row in or_lines.iterrows():
    line_name = str(row.get('Line Name', '')).strip()
    geom = row.geometry
    if geom is None or geom.geom_type != 'LineString':
        continue
    
    # Check each metro station
    for _, mrow in metro_stations.iterrows():
        mpt = mrow.geometry
        if mpt is None:
            continue
        # Distance from metro station to OR line
        d = geom.distance(mpt) * 108.5
        if d < INTERCHANGE_THRESHOLD_KM:
            # Find the nearest point on the OR line
            nearest = geom.interpolate(geom.project(mpt))
            d_chuo = dist_km(nearest, okami_chuo)
            if d_chuo <= MAX_RADIUS_KM:
                mname = str(mrow.get('name_en', '')).strip()
                mlc = str(mrow.get('line_code', '')).strip()
                mseq = int(mrow.get('sequence', 0))
                metro_ic_points.append((nearest, line_name, f"{mlc}{mseq:02d} {mname}", '', d_chuo))
    
    # Check each Shinkansen station
    for _, srow in shinkansen.iterrows():
        spt = srow.geometry
        if spt is None:
            continue
        d = geom.distance(spt) * 108.5
        if d < INTERCHANGE_THRESHOLD_KM:
            nearest = geom.interpolate(geom.project(spt))
            d_chuo = dist_km(nearest, okami_chuo)
            if d_chuo <= MAX_RADIUS_KM:
                sname = str(srow.get('Name', '')).strip()
                metro_ic_points.append((nearest, line_name, '', sname, d_chuo))

print(f"Total metro/Shinkansen interchange points: {len(metro_ic_points)}")

# ============================================================
# STEP 3: Generate stations for each OR line
# ============================================================
print("\n=== GENERATING STATIONS ===\n")

all_stations = []
station_id = 1

for idx, row in or_lines.iterrows():
    line_name = str(row.get('Line Name', '')).strip()
    geom = row.geometry
    if geom is None:
        continue
    if geom.geom_type == 'MultiLineString':
        coords = []
        for part in geom.geoms:
            coords.extend(list(part.coords))
        geom = LineString(coords)
    if geom.geom_type != 'LineString':
        continue
    
    coords = list(geom.coords)
    if len(coords) < 2:
        continue
    
    is_loop = coords[0][0] == coords[-1][0] and coords[0][1] == coords[-1][1]
    
    # Collect all "must-place" points on this line:
    # 1. OR-to-OR hubs
    # 2. Metro interchanges
    # 3. Shinkansen interchanges
    must_place = []  # (distance_along_line_deg, point, label)
    
    # OR hubs on this line
    for hub_pt, hub_lines, d_chuo in or_hubs:
        if line_name in hub_lines:
            # Find the point on this line closest to the hub
            proj = geom.project(hub_pt)
            pt_on_line = geom.interpolate(proj)
            d_chuo = dist_km(pt_on_line, okami_chuo)
            if d_chuo <= MAX_RADIUS_KM:
                other_lines = hub_lines - {line_name}
                label = f"HUB: {', '.join(sorted(other_lines))}"
                must_place.append((proj, pt_on_line, label))
    
    # Metro/Shinkansen interchanges on this line
    for pt, ln, metro_info, shinkansen_info, d_chuo in metro_ic_points:
        if ln == line_name:
            proj = geom.project(pt)
            label = ''
            if metro_info:
                label += f"Metro: {metro_info}"
            if shinkansen_info:
                label += f"Shinkansen: {shinkansen_info}"
            must_place.append((proj, pt, label))
    
    # Sort must-place points by distance along line
    must_place.sort(key=lambda x: x[0])
    
    # Now generate stations: start from the beginning, place at regular intervals,
    # but ensure all must-place points get a station
    placed = []  # (distance_along_deg, point, d_chuo, is_hub, hub_label)
    
    # Walk the line from start to end
    total_length_deg = geom.length
    
    # Collect all candidate positions (regular spacing + must-place)
    candidates = []
    
    # Regular spacing
    current = 0.0
    while current < total_length_deg:
        pt = geom.interpolate(current)
        d_chuo = dist_km(pt, okami_chuo)
        if d_chuo <= MAX_RADIUS_KM:
            candidates.append((current, pt, d_chuo, False, ''))
        spacing = get_spacing(d_chuo)
        current += km_to_deg(spacing)
    
    # Add must-place points
    for proj, pt, label in must_place:
        d_chuo = dist_km(pt, okami_chuo)
        if d_chuo <= MAX_RADIUS_KM:
            candidates.append((proj, pt, d_chuo, True, label))
    
    # Sort by position along line
    candidates.sort(key=lambda x: x[0])
    
    # Deduplicate: remove candidates that are too close together
    # Prioritize hub/interchange points over regular points
    MIN_SPACING_DEG = km_to_deg(MIN_STATION_SPACING_KM)
    
    final = []
    for proj, pt, d_chuo, is_hub, label in candidates:
        # Check if too close to previous station
        too_close = False
        for f_proj, f_pt, f_d, f_hub, f_label in final:
            if abs(proj - f_proj) < MIN_SPACING_DEG:
                if is_hub and not f_hub:
                    # Replace the non-hub with this hub
                    final.remove((f_proj, f_pt, f_d, f_hub, f_label))
                    break
                else:
                    too_close = True
                    break
        
        if not too_close:
            final.append((proj, pt, d_chuo, is_hub, label))
    
    # Snap to metro/Shinkansen if close
    for i, (proj, pt, d_chuo, is_hub, label) in enumerate(final):
        for _, mrow in metro_stations.iterrows():
            mpt = mrow.geometry
            if mpt and dist_km(pt, mpt) < INTERCHANGE_THRESHOLD_KM:
                final[i] = (proj, mpt, d_chuo, True, label)
                break
        for _, srow in shinkansen.iterrows():
            spt = srow.geometry
            if spt and dist_km(pt, spt) < INTERCHANGE_THRESHOLD_KM:
                final[i] = (proj, spt, d_chuo, True, label)
                break
    
    # Assign sequence and add to output
    for seq, (proj, pt, d_chuo, is_hub, label) in enumerate(final, start=1):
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
        
        # Find nearby OR lines (for OR-to-OR interchange)
        or_ic = []
        for other_idx, other_row in or_lines.iterrows():
            other_name = str(other_row.get('Line Name', '')).strip()
            if other_name == line_name:
                continue
            other_geom = other_row.geometry
            if other_geom and other_geom.distance(pt) * 108.5 < OR_INTERCHANGE_THRESHOLD_KM:
                or_ic.append(other_name)
        
        all_stations.append({
            'station_id': station_id,
            'line_name': line_name,
            'sequence': seq,
            'geometry': pt,
            'dist_from_chuo_km': round(d_chuo, 1),
            'is_hub': is_hub,
            'hub_info': label,
            'metro_interchange': '; '.join(metro_ic) if metro_ic else '',
            'shinkansen_interchange': '; '.join(shinkansen_ic) if shinkansen_ic else '',
            'or_interchange': '; '.join(or_ic) if or_ic else '',
        })
        station_id += 1
    
    hub_count = sum(1 for _, _, _, h, _ in final if h)
    print(f"  {line_name:40s}  {len(final):3d} stations  ({hub_count} hubs)")

# --- Create GeoDataFrame ---
stations_gdf = gpd.GeoDataFrame(all_stations, geometry='geometry', crs='EPSG:4326')

print(f"\nTotal OR stations: {len(stations_gdf)}")
print(f"Stations with metro interchange: {len(stations_gdf[stations_gdf['metro_interchange'] != ''])}")
print(f"Stations with Shinkansen interchange: {len(stations_gdf[stations_gdf['shinkansen_interchange'] != ''])}")
print(f"Stations with OR interchange: {len(stations_gdf[stations_gdf['or_interchange'] != ''])}")
print(f"Hub stations: {len(stations_gdf[stations_gdf['is_hub'] == True])}")

# --- Print interchange summary ---
print("\n=== INTERCHANGE STATIONS ===")
for _, srow in stations_gdf.iterrows():
    if srow['metro_interchange'] or srow['shinkansen_interchange'] or srow['or_interchange']:
        hub_marker = ' [HUB]' if srow['is_hub'] else ''
        print(f"  {srow['line_name']:35s} s{srow['sequence']:02d}  d={srow['dist_from_chuo_km']:.1f}km{hub_marker}")
        if srow['or_interchange']:
            print(f"    OR: {srow['or_interchange']}")
        if srow['metro_interchange']:
            print(f"    Metro: {srow['metro_interchange']}")
        if srow['shinkansen_interchange']:
            print(f"    Shinkansen: {srow['shinkansen_interchange']}")

# --- Save ---
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v2.gpkg'

# Delete existing file if it exists
if os.path.exists(output_path):
    try:
        os.remove(output_path)
    except PermissionError:
        print("WARNING: Could not delete existing file (locked). Writing to alternate name.")
        output_path = output_path.replace('.gpkg', ' (new).gpkg')

stations_gdf.to_file(output_path, layer='OR Stations', driver='GPKG')
print(f"\nSaved to: {output_path}")
print(f"  {len(stations_gdf)} stations, {len(stations_gdf['line_name'].unique())} lines")
