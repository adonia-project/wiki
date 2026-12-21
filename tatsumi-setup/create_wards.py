import geopandas as gpd
import json, sys
from shapely.ops import voronoi_diagram, unary_union
from shapely.geometry import MultiPoint, Point, box
sys.stdout.reconfigure(encoding='utf-8')

gpkg_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
ward_json = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\ward_alloc.json'
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

# Load stations
gdf = gpd.read_file(gpkg_path)
print(f"Loaded {len(gdf)} stations")

# Load ward data for ward assignments
with open(ward_json, 'r', encoding='utf-8') as f:
    ward_data = json.load(f)

# Build station_id -> ward lookup
ward_lookup = {}
for sid, s in ward_data.items():
    ward_lookup[str(sid)] = s['ward']
# Also use the ward column directly from gdf
if 'ward' in gdf.columns:
    for idx, row in gdf.iterrows():
        sid = str(row['station_id']) if row['station_id'] else ''
        w = row['ward']
        if w:
            ward_lookup[sid] = w

# Create Voronoi diagram from all station points
points = [row.geometry for _, row in gdf.iterrows() if row.geometry is not None]
mp = MultiPoint(points)
print(f"Creating Voronoi diagram from {len(points)} points...")

# Clip to a bounding box around all stations (with padding)
bounds = gdf.total_bounds  # minx, miny, maxx, maxy
pad = 0.02  # ~2km padding
clip_box = box(bounds[0]-pad, bounds[1]-pad, bounds[2]+pad, bounds[3]+pad)

regions = voronoi_diagram(mp, envelope=clip_box)
print(f"Generated {len(regions.geoms)} Voronoi cells")

# Assign each cell to a ward based on the station it contains
cell_wards = []
for region in regions.geoms:
    # Find which station point is inside this region
    ward = ''
    for idx, row in gdf.iterrows():
        if row.geometry and region.contains(row.geometry):
            sid = str(row['station_id']) if row['station_id'] else ''
            ward = ward_lookup.get(sid, row.get('ward', ''))
            break
    if not ward:
        ward = 'Unknown'
    cell_wards.append((region, ward))

# Merge cells by ward
print("Merging cells by ward...")
ward_polygons = {}
for geom, ward in cell_wards:
    if ward not in ward_polygons:
        ward_polygons[ward] = []
    ward_polygons[ward].append(geom)

ward_records = []
for ward, geoms in ward_polygons.items():
    merged = unary_union(geoms)
    # Calculate area in km² (approximate)
    area_deg = merged.area
    area_km2 = area_deg * 111 * 111 * 0.9  # rough conversion at 16S latitude
    ward_records.append({
        'ward': ward,
        'area_km2': round(area_km2, 1),
        'geometry': merged
    })

ward_gdf = gpd.GeoDataFrame(ward_records, crs='EPSG:4326')
print(f"\nCreated {len(ward_gdf)} ward polygons:")
for _, row in ward_gdf.iterrows():
    print(f"  {row['ward']}: {row['area_km2']} km²")

# Save
ward_gdf.to_file(output_path, driver='GPKG')
print(f"\nSaved to: {output_path}")
