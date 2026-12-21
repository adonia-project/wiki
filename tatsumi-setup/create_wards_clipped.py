import geopandas as gpd
import json, sys
from shapely.ops import voronoi_diagram, unary_union
from shapely.geometry import MultiPoint, box
sys.stdout.reconfigure(encoding='utf-8')

# Paths
station_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'
ward_json = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\ward_alloc.json'
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

# Load station data
stations = gpd.read_file(station_gpkg)
print(f"Loaded {len(stations)} stations")

# Load ward assignments
with open(ward_json, 'r', encoding='utf-8') as f:
    ward_data = json.load(f)

ward_lookup = {}
for sid, s in ward_data.items():
    ward_lookup[str(sid)] = s['ward']
# Also use ward column from gdf
if 'ward' in stations.columns:
    for idx, row in stations.iterrows():
        sid = str(row['station_id']) if row['station_id'] else ''
        w = row.get('ward', '')
        if w:
            ward_lookup[sid] = w

# Load municipal boundaries
muni = gpd.read_file(muni_gpkg)
print(f"Loaded {len(muni)} municipalities")

# Get Okami city boundary (the main city with the 18 special wards)
okami_boundary = muni[muni['Name'] == 'Okami'].geometry.iloc[0]
print(f"Okami boundary area: {okami_boundary.area:.4f} deg²")

# Filter stations inside Okami city boundary
stations_in_okami = stations[stations.geometry.within(okami_boundary)]
print(f"Stations inside Okami: {len(stations_in_okami)}")

# Filter stations outside (in suburban municipalities)
stations_outside = stations[~stations.geometry.within(okami_boundary)]
print(f"Stations outside Okami: {len(stations_outside)}")

# Create Voronoi diagram for stations INSIDE Okami only
points_in = [row.geometry for _, row in stations_in_okami.iterrows() if row.geometry is not None]
mp = MultiPoint(points_in)
print(f"Creating Voronoi from {len(points_in)} points inside Okami...")

# Clip Voronoi to Okami boundary
regions = voronoi_diagram(mp, envelope=okami_boundary)
print(f"Generated {len(regions.geoms)} Voronoi cells")

# Assign each cell to a ward
cell_wards = []
for region in regions.geoms:
    ward = ''
    for idx, row in stations_in_okami.iterrows():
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
    ward_polygons.setdefault(ward, []).append(geom)

ward_records = []
for ward, geoms in ward_polygons.items():
    merged = unary_union(geoms)
    # Clip to Okami boundary
    merged = merged.intersection(okami_boundary)
    area_km2 = merged.geodesic_area if hasattr(merged, 'geodesic_area') else 0
    if not area_km2:
        # Approximate: 1 deg² ≈ 111² * cos(16°) ≈ 11800 km² at 16S
        area_km2 = round(merged.area * 111 * 111 * 0.96, 1)
    ward_records.append({
        'ward': ward,
        'area_km2': round(area_km2, 1),
        'geometry': merged
    })

ward_gdf = gpd.GeoDataFrame(ward_records, crs='EPSG:4326')
print(f"\nCreated {len(ward_gdf)} ward polygons (clipped to Okami boundary):")
for _, row in ward_gdf.iterrows():
    print(f"  {row['ward']}: {row['area_km2']} km²")

# Save
ward_gdf.to_file(output_path, driver='GPKG')
print(f"\nSaved to: {output_path}")
