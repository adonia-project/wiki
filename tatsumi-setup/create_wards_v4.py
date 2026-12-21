import geopandas as gpd
import json, sys
from shapely.ops import split, voronoi_diagram, unary_union
from shapely.geometry import MultiPoint, box, LineString, Polygon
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
print(f"Rivers crossing Okami boundary: {len(okami_rivers)}")

# Also add manual split lines for island boundaries that don't have rivers
# These should extend across the full Okami boundary
manual_lines = [
    # Line between Tenkyo-jima and Mugishima (no river in GIS)
    LineString([(158.10, -16.755), (158.32, -16.755)]),
    # Line between Mugishima and Nagashima (no river in GIS)
    LineString([(158.10, -16.775), (158.32, -16.775)]),
    # Line between Nagashima and Tamashima (follows River 0 roughly)
    LineString([(158.10, -16.795), (158.32, -16.795)]),
    # Line between Tamashima and Ryubi-jima (follows River 2 roughly)
    LineString([(158.10, -16.82), (158.32, -16.82)]),
    # North boundary of islands (follows River 1 roughly)
    LineString([(158.10, -16.73), (158.32, -16.73)]),
    # South boundary of islands
    LineString([(158.10, -16.85), (158.32, -16.85)]),
    # East-west split through the islands (for ward subdivisions)
    LineString([(158.22, -16.73), (158.22, -16.85)]),
    # East boundary of islands
    LineString([(158.30, -16.65), (158.30, -16.90)]),
    # West boundary of islands
    LineString([(158.15, -16.65), (158.15, -16.90)]),
]

# Combine all split lines
all_lines = list(okami_rivers.geometry) + manual_lines

# Split the Okami polygon along all lines
current = okami
for line in all_lines:
    # Ensure line extends beyond the polygon
    result = split(current, line)
    if result.geom_type == 'GeometryCollection':
        polys = [g for g in result.geoms if g.geom_type == 'Polygon' and not g.is_empty]
        if len(polys) > 1:
            current = unary_union(polys)
            # Keep as MultiPolygon for further splitting
current = unary_union([g for g in (current.geoms if hasattr(current, 'geoms') else [current]) if g.geom_type == 'Polygon'])

# Get all pieces
if hasattr(current, 'geoms'):
    pieces = [g for g in current.geoms if g.geom_type == 'Polygon' and g.area > 0.000001]
else:
    pieces = [current]

print(f"\nSplit into {len(pieces)} pieces")

# For each piece, find dominant ward from stations
piece_wards = []
for i, piece in enumerate(pieces):
    b = piece.bounds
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
        dominant = 'Unknown'

    area_km2 = round(piece.area * 111 * 111 * 0.96, 1)
    piece_wards.append((piece, dominant, area_km2, len(stations_in), ward_counts))
    print(f"  Piece {i}: {dominant} ({area_km2} km², {len(stations_in)} stations) bounds=({b[0]:.3f}-{b[2]:.3f}, {b[1]:.3f}-{b[3]:.3f})")

# Merge pieces by ward
ward_polys = {}
for piece, ward, area, n_stations, counts in piece_wards:
    ward_polys.setdefault(ward, []).append(piece)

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
