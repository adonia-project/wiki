import geopandas as gpd
from shapely.geometry import LineString, Point
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg'
gdf = gpd.read_file(path, layer='01_OKAMI PRIVATE RAILWAYS')

def simplify_line(coords, tolerance):
    """Douglas-Peucker style simplification — keep points that deviate from the chord."""
    if len(coords) < 3:
        return coords
    
    # Calculate total line length to set tolerance proportionally
    total_len = 0
    for i in range(len(coords)-1):
        dx = (coords[i+1][0] - coords[i][0]) * 106.5
        dy = (coords[i+1][1] - coords[i][1]) * 111.0
        total_len += math.sqrt(dx**2 + dy**2)
    
    # Tolerance proportional to line length, but capped
    tol = min(tolerance, total_len * 0.003)  # max 0.3% of line length
    tol = max(tol, 0.0005)  # minimum 50m
    
    result = [coords[0]]
    for i in range(1, len(coords)-1):
        prev = result[-1]
        next_pt = coords[i+1]
        
        px, py = coords[i]
        ax, ay = prev
        bx, by = next_pt
        
        dx = bx - ax
        dy = by - ay
        if dx == 0 and dy == 0:
            continue
        
        # Perpendicular distance from point to line
        t = ((px - ax) * dx + (py - ay) * dy) / (dx*dx + dy*dy)
        t = max(0, min(1, t))
        proj_x = ax + t * dx
        proj_y = ay + t * dy
        dist = math.sqrt((px - proj_x)**2 + (py - proj_y)**2)
        
        if dist > tol:
            result.append(coords[i])
    
    result.append(coords[-1])
    return result

def smooth_moving_avg(coords, window=5):
    """Smooth coordinates using a moving average."""
    if len(coords) < 4:
        return coords
    
    smoothed = [coords[0]]
    for i in range(1, len(coords)-1):
        start = max(0, i - window // 2)
        end = min(len(coords), i + window // 2 + 1)
        xs = [coords[j][0] for j in range(start, end)]
        ys = [coords[j][1] for j in range(start, end)]
        smoothed.append((sum(xs)/len(xs), sum(ys)/len(ys)))
    smoothed.append(coords[-1])
    return smoothed

# Apply gentler smoothing
print("=== GENTLER SMOOTHING ===\n")
smoothed_lines = []
for idx, row in gdf.iterrows():
    name = str(row.get('line_name', '')).strip()
    geom = row.geometry
    coords = list(geom.coords)
    
    # Step 1: Simplify with proportional tolerance
    simplified = simplify_line(coords, tolerance=0.001)
    
    # Step 2: Smooth
    smoothed = smooth_moving_avg(simplified, window=5)
    
    # Step 3: Remove points that are too close together (< 100m)
    final = [smoothed[0]]
    for i in range(1, len(smoothed)):
        dx = (smoothed[i][0] - final[-1][0]) * 106.5
        dy = (smoothed[i][1] - final[-1][1]) * 111.0
        d = math.sqrt(dx**2 + dy**2)
        if d > 0.1 or i == len(smoothed)-1:  # Keep if >100m or last point
            final.append(smoothed[i])
    
    old_len = len(coords)
    new_len = len(final)
    
    # Calculate line length
    total_km = 0
    for i in range(len(final)-1):
        dx = (final[i+1][0] - final[i][0]) * 106.5
        dy = (final[i+1][1] - final[i][1]) * 111.0
        total_km += math.sqrt(dx**2 + dy**2)
    
    print(f"  {name:45s}  {old_len:4d} -> {new_len:4d}  {total_km:.1f}km")
    
    smoothed_lines.append({
        'line_name': name,
        'geometry': LineString(final)
    })

# Save
smoothed_gdf = gpd.GeoDataFrame(smoothed_lines, crs='EPSG:4326')
out_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS SMOOTHED.gpkg'
smoothed_gdf.to_file(out_path, layer='Private Railways Smoothed', driver='GPKG')
print(f"\nSaved to {out_path}")
print(f"  {len(smoothed_gdf)} lines")
