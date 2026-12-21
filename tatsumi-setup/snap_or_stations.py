import geopandas as gpd
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
import sys, os
sys.stdout.reconfigure(encoding='utf-8')

# Read OR lines
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\Okami City Netwrok.gpkg'
or_lines = gpd.read_file(or_path, layer='Okami City Netwrok')

# Read existing OR stations v2
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v2.gpkg'
stations = gpd.read_file(stations_path, layer='OR Stations')

print(f"Loaded {len(stations)} stations across {len(or_lines)} OR line segments")

# Build a lookup: for each line_name, collect all line geometries with that name
# (some lines like "OR Minato Line" have multiple segments)
from collections import defaultdict
line_geoms = defaultdict(list)
for _, row in or_lines.iterrows():
    name = str(row.get('Line Name', '')).strip()
    geom = row.geometry
    if geom and geom.geom_type == 'LineString':
        line_geoms[name].append(geom)
    elif geom and geom.geom_type == 'MultiLineString':
        for part in geom.geoms:
            line_geoms[name].append(part)

# Also build a list of ALL OR line geometries for snapping stray stations
all_geoms = []
all_names = []
for _, row in or_lines.iterrows():
    name = str(row.get('Line Name', '')).strip()
    geom = row.geometry
    if geom and geom.geom_type == 'LineString':
        all_geoms.append(geom)
        all_names.append(name)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

# Snap every station to the nearest point on its own line
# If a station is a hub that was placed between two lines, snap it to the nearest line
snapped_count = 0
moved_count = 0

for idx, row in stations.iterrows():
    pt = row.geometry
    line_name = str(row.get('line_name', '')).strip()
    
    # Find the nearest point on this station's own line
    own_geoms = line_geoms.get(line_name, [])
    
    best_pt = pt
    best_dist = float('inf')
    
    for geom in own_geoms:
        # Find nearest point on this line segment
        np = nearest_points(pt, geom)[1]  # [0] is the point itself, [1] is on the line
        d = dist_km(pt, np)
        if d < best_dist:
            best_dist = d
            best_pt = Point(np)
    
    # If the station is still far from its own line (> 500m), 
    # it might be a hub placed between two lines — try ALL lines
    if best_dist > 0.5:
        for geom, name in zip(all_geoms, all_names):
            np = nearest_points(pt, geom)[1]
            d = dist_km(pt, np)
            if d < best_dist:
                best_dist = d
                best_pt = Point(np)
                # Update the line_name to the line it's actually on
                if d < 0.5 and name != line_name:
                    stations.at[idx, 'line_name'] = name
                    snapped_count += 1
    
    # Check if we moved the station
    if dist_km(pt, best_pt) > 0.01:  # more than ~10m
        moved_count += 1
    
    stations.at[idx, 'geometry'] = best_pt

print(f"\nSnapped {snapped_count} stations to a different line (were stray)")
print(f"Moved {moved_count} stations to snap to line geometry")

# Verify: check that all stations are now within 50m of their line
max_dist = 0
worst_station = None
for idx, row in stations.iterrows():
    pt = row.geometry
    line_name = str(row.get('line_name', '')).strip()
    own_geoms = line_geoms.get(line_name, [])
    
    min_d = float('inf')
    for geom in own_geoms:
        d = dist_km(pt, nearest_points(pt, geom)[1])
        if d < min_d:
            min_d = d
    
    if min_d > max_dist:
        max_dist = min_d
        worst_station = (line_name, int(row.get('sequence', 0)), pt.x, pt.y, min_d)

print(f"\nMax distance from any station to its line: {max_dist:.3f} km")
if worst_station and max_dist > 0.1:
    print(f"  Worst: {worst_station[0]} s{worst_station[1]:02d} at ({worst_station[2]:.4f},{worst_station[3]:.4f}) d={worst_station[4]:.3f}km")

# Save
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v3.gpkg'
stations.to_file(output_path, layer='OR Stations', driver='GPKG')
print(f"\nSaved to: {output_path}")
print(f"  {len(stations)} stations")

# Print summary by line
print("\n=== STATIONS BY LINE ===")
for line_name in sorted(stations['line_name'].unique()):
    count = len(stations[stations['line_name'] == line_name])
    hubs = len(stations[(stations['line_name'] == line_name) & (stations['is_hub'] == True)])
    print(f"  {line_name:40s}  {count:3d} stations  ({hubs} hubs)")
