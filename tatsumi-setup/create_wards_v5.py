import geopandas as gpd
import json, sys
from shapely.ops import voronoi_diagram, unary_union
from shapely.geometry import MultiPoint, box, LineString, Polygon
from shapely import affinity
sys.stdout.reconfigure(encoding='utf-8')

station_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'
rivers_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\OKAIKEN PHYSICAL MAP\OKAIKEN_RIVERS_FINAL.gpkg'
ward_json = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\ward_alloc.json'
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

# Load data
stations = gpd.read_file(station_gpkg)
muni = gpd.read_file(muni_gpkg)
rivers = gpd.read_file(rivers_gpkg).to_crs('EPSG:4326')
okami = muni[muni['Name'] == 'Okami'].geometry.iloc[0]
b = okami.bounds  # 158.078, -16.895, 158.371, -16.658

with open(ward_json, 'r', encoding='utf-8') as f:
    ward_data = json.load(f)
ward_lookup = {}
for sid, s in ward_data.items():
    ward_lookup[str(sid)] = s['ward']
if 'ward' in stations.columns:
    for idx, row in stations.iterrows():
        sid = str(row['station_id']) if row['station_id'] else ''
        w = row.get('ward', '')
        if w:
            ward_lookup[sid] = w

# Get rivers that cross Okami
okami_rivers = rivers[rivers.geometry.crosses(okami.boundary)]

# Extend each river line to fully cross the Okami boundary
def extend_line(line, bounds, margin=0.05):
    """Extend a line to cross the full boundary box"""
    coords = list(line.coords)
    if len(coords) < 2:
        return line
    # Get direction
    x0, y0 = coords[0]
    x1, y1 = coords[-1]
    dx = x1 - x0
    dy = y1 - y0
    if dx == 0 and dy == 0:
        return line
    # Extend both ends
    length = max(abs(dx), abs(dy))
    if length == 0:
        return line
    ux, uy = dx/length, dy/length
    # Extend start backwards
    new_x0 = x0 - ux * margin
    new_y0 = y0 - uy * margin
    # Extend end forwards
    new_x1 = x1 + ux * margin
    new_y1 = y1 + uy * margin
    return LineString([(new_x0, new_y0), (new_x1, new_y1)])

# Create split lines: extended rivers + manual lines
split_lines = []
for _, row in okami_rivers.iterrows():
    extended = extend_line(row.geometry, b)
    split_lines.append(extended)

# Manual lines (full width of boundary)
manual_lines = [
    LineString([(b[0]-0.05, -16.73), (b[2]+0.05, -16.73)]),
    LineString([(b[0]-0.05, -16.755), (b[2]+0.05, -16.755)]),
    LineString([(b[0]-0.05, -16.775), (b[2]+0.05, -16.775)]),
    LineString([(b[0]-0.05, -16.795), (b[2]+0.05, -16.795)]),
    LineString([(b[0]-0.05, -16.82), (b[2]+0.05, -16.82)]),
    LineString([(b[0]-0.05, -16.85), (b[2]+0.05, -16.85)]),
    LineString([(158.15, b[1]-0.05), (158.15, b[3]+0.05)]),
    LineString([(158.22, b[1]-0.05), (158.22, b[3]+0.05)]),
    LineString([(158.30, b[1]-0.05), (158.30, b[3]+0.05)]),
]
split_lines.extend(manual_lines)

# Use a different approach: create a grid of lines, then use polygonize
from shapely.ops import polygonize, linemerge

# Create a boundary line
boundary_line = okami.boundary

# Combine all lines
all_lines = split_lines + [boundary_line]

# Merge into a network and polygonize
merged_lines = linemerge(unary_union(all_lines))
polys = list(polygonize(merged_lines))
print(f"Polygonized into {len(polys)} pieces")

# Filter to pieces inside Okami
pieces = []
for p in polys:
    if p.centroid.within(okami) or p.intersects(okami):
        clipped = p.intersection(okami)
        if not clipped.is_empty and clipped.area > 0.000001:
            if clipped.geom_type == 'Polygon':
                pieces.append(clipped)
            elif clipped.geom_type == 'MultiPolygon':
                for part in clipped.geoms:
                    if part.area > 0.000001:
                        pieces.append(part)

print(f"Pieces inside Okami: {len(pieces)}")

# Assign each piece to a ward based on stations
ward_polys = {}
for i, piece in enumerate(pieces):
    stations_in = stations[stations.geometry.within(piece)]
    ward_counts = {}
    for _, row in stations_in.iterrows():
        sid = str(row['station_id']) if row['station_id'] else ''
        w = ward_lookup.get(sid, row.get('ward', ''))
        if w:
            ward_counts[w] = ward_counts.get(w, 0) + 1

    if ward_counts:
        dominant = max(ward_counts, key=ward_counts.get)
    else:
        # Use centroid location to determine ward
        cx, cy = piece.centroid.x, piece.centroid.y
        dominant = 'Unknown'

    ward_polys.setdefault(dominant, []).append(piece)
    area_km2 = round(piece.area * 111 * 111 * 0.96, 1)
    bb = piece.bounds
    print(f"  Piece {i}: {dominant} ({area_km2} km², {len(stations_in)} st) ({bb[0]:.3f}-{bb[2]:.3f}, {bb[1]:.3f}-{bb[3]:.3f})")

# Merge by ward
ward_records = []
for ward, geoms in ward_polys.items():
    merged = unary_union(geoms)
    merged = merged.intersection(okami)
    area_km2 = round(merged.area * 111 * 111 * 0.96, 1)
    ward_records.append({'ward': ward, 'area_km2': area_km2, 'geometry': merged})

ward_gdf = gpd.GeoDataFrame(ward_records, crs='EPSG:4326')
print(f"\nFinal wards: {len(ward_gdf)}")
for _, row in ward_gdf.iterrows():
    print(f"  {row['ward']}: {row['area_km2']} km²")

ward_gdf.to_file(output_path, driver='GPKG')
print(f"\nSaved to: {output_path}")
