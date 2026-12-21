import geopandas as gpd
from shapely.geometry import LineString, Point
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg'
gdf = gpd.read_file(path, layer='01_OKAMI PRIVATE RAILWAYS')

# Smooth lines using shapely's simplify + buffer approach
# First, let's check how jagged the lines are
print("=== LINE SMOOTHING ANALYSIS ===\n")

for idx, row in gdf.iterrows():
    name = str(row.get('line_name', '')).strip()
    geom = row.geometry
    coords = list(geom.coords)
    
    # Calculate segment lengths to find jaggedness
    seg_lengths = []
    for i in range(len(coords)-1):
        dx = (coords[i+1][0] - coords[i][0]) * 106.5
        dy = (coords[i+1][1] - coords[i][1]) * 111.0
        seg_lengths.append(math.sqrt(dx**2 + dy**2))
    
    avg_seg = sum(seg_lengths) / len(seg_lengths) if seg_lengths else 0
    min_seg = min(seg_lengths) if seg_lengths else 0
    max_seg = max(seg_lengths) if seg_lengths else 0
    tiny_segs = sum(1 for s in seg_lengths if s < 0.1)  # <100m segments = jagged
    
    print(f"  {name:45s}  vertices={len(coords):4d}  avg_seg={avg_seg:.3f}km  min={min_seg:.3f}km  max={max_seg:.3f}km  tiny_segs={tiny_segs}")

# Smooth using moving average on coordinates
print("\n=== SMOOTHING LINES ===\n")

def smooth_line(coords, window=3):
    """Smooth a line by averaging each point with its neighbors."""
    if len(coords) < 3:
        return coords
    
    smoothed = [coords[0]]  # Keep first point
    for i in range(1, len(coords)-1):
        # Average over a window
        start = max(0, i - window // 2)
        end = min(len(coords), i + window // 2 + 1)
        xs = [coords[j][0] for j in range(start, end)]
        ys = [coords[j][1] for j in range(start, end)]
        smoothed.append((sum(xs)/len(xs), sum(ys)/len(ys)))
    smoothed.append(coords[-1])  # Keep last point
    return smoothed

def simplify_line(coords, tolerance=0.002):
    """Remove points that are within tolerance of the line between their neighbors."""
    if len(coords) < 3:
        return coords
    
    result = [coords[0]]
    for i in range(1, len(coords)-1):
        # Distance from this point to the line between prev and next
        prev = result[-1]
        next_pt = coords[i+1]
        
        # Point-to-line distance (simplified)
        px, py = coords[i]
        ax, ay = prev
        bx, by = next_pt
        
        dx = bx - ax
        dy = by - ay
        if dx == 0 and dy == 0:
            continue  # Skip duplicate
        
        t = ((px - ax) * dx + (py - ay) * dy) / (dx*dx + dy*dy)
        t = max(0, min(1, t))
        proj_x = ax + t * dx
        proj_y = ay + t * dy
        dist = math.sqrt((px - proj_x)**2 + (py - proj_y)**2)
        
        if dist > tolerance:
            result.append(coords[i])
    
    result.append(coords[-1])
    return result

# Apply smoothing: first simplify to remove jitter, then smooth
smoothed_lines = []
for idx, row in gdf.iterrows():
    name = str(row.get('line_name', '')).strip()
    geom = row.geometry
    coords = list(geom.coords)
    
    # Step 1: Simplify to remove tiny zigzags
    simplified = simplify_line(coords, tolerance=0.0015)  # ~150m tolerance
    
    # Step 2: Smooth with moving average
    smoothed = smooth_line(simplified, window=5)
    
    # Step 3: Simplify again to remove any new jitter
    final = simplify_line(smoothed, tolerance=0.001)
    
    old_len = len(coords)
    new_len = len(final)
    reduction = (1 - new_len/old_len) * 100
    
    print(f"  {name:45s}  {old_len:4d} -> {new_len:4d} vertices  ({reduction:.0f}% reduction)")
    
    smoothed_lines.append({
        'line_name': name,
        'geometry': LineString(final)
    })

# Save smoothed lines
smoothed_gdf = gpd.GeoDataFrame(smoothed_lines, crs='EPSG:4326')
out_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg'

# Write to a new layer, preserving the original
smoothed_gdf.to_file(out_path, layer='01_OKAMI PRIVATE RAILWAYS SMOOTHED', driver='GPKG')
print(f"\nSaved smoothed lines to new layer '01_OKAMI PRIVATE RAILWAYS SMOOTHED'")
print(f"  {len(smoothed_gdf)} lines")
