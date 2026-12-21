import geopandas as gpd
import json, sys
from shapely.ops import voronoi_diagram, unary_union, split, linemerge
from shapely.geometry import MultiPoint, MultiLineString, box, Polygon, LineString
from shapely import buffer
sys.stdout.reconfigure(encoding='utf-8')

# Paths
station_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'
rivers_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\OKAIKEN PHYSICAL MAP\OKAIKEN_RIVERS_FINAL.gpkg'
ward_json = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\ward_alloc.json'
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

# Load data
stations = gpd.read_file(station_gpkg)
muni = gpd.read_file(muni_gpkg)
rivers = gpd.read_file(rivers_gpkg).to_crs('EPSG:4326')
okami_boundary = muni[muni['Name'] == 'Okami'].geometry.iloc[0]

# Load ward assignments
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

# Get rivers that intersect Okami boundary
okami_rivers = rivers[rivers.geometry.intersects(okami_boundary)]
print(f"Rivers intersecting Okami: {len(okami_rivers)}")

# Buffer rivers to create cut lines (thin strips)
# Use ~100m buffer (0.001 degrees ≈ 111m)
river_buffer = okami_rivers.geometry.buffer(0.0005)
river_union = unary_union(river_buffer)

# Subtract rivers from Okami boundary to get island pieces
land_pieces = okami_boundary.difference(river_union)
print(f"Land pieces after river cuts: {len(land_pieces.geoms) if land_pieces.geom_type == 'MultiPolygon' else 1}")

# For each land piece, find which stations are inside
pieces = list(land_pieces.geoms) if land_pieces.geom_type == 'MultiPolygon' else [land_pieces]
print("\nLand pieces:")
for i, piece in enumerate(pieces):
    b = piece.bounds
    stations_in = stations[stations.geometry.within(piece)]
    wards_in = set()
    for _, row in stations_in.iterrows():
        sid = str(row['station_id']) if row['station_id'] else ''
        w = ward_lookup.get(sid, row.get('ward', ''))
        if w:
            wards_in.add(w)
    print(f"  Piece {i}: lon {b[0]:.3f}-{b[2]:.3f}, lat {b[1]:.3f}-{b[3]:.3f}, area {piece.area:.6f}, {len(stations_in)} stations, wards: {wards_in}")

# Now create Voronoi within each land piece, then merge by ward
all_ward_polys = {}

for i, piece in enumerate(pieces):
    stations_in = stations[stations.geometry.within(piece)]
    if len(stations_in) < 3:
        # Too few stations for Voronoi — assign entire piece to dominant ward
        if len(stations_in) > 0:
            sid = str(stations_in.iloc[0]['station_id']) if stations_in.iloc[0]['station_id'] else ''
            w = ward_lookup.get(sid, stations_in.iloc[0].get('ward', 'Unknown'))
        else:
            w = 'Unknown'
        all_ward_polys.setdefault(w, []).append(piece)
        continue

    points = [row.geometry for _, row in stations_in.iterrows() if row.geometry]
    mp = MultiPoint(points)
    try:
        regions = voronoi_diagram(mp, envelope=piece)
    except Exception:
        # If Voronoi fails, assign entire piece to dominant ward
        ward_counts = {}
        for _, row in stations_in.iterrows():
            sid = str(row['station_id']) if row['station_id'] else ''
            w = ward_lookup.get(sid, row.get('ward', 'Unknown'))
            ward_counts[w] = ward_counts.get(w, 0) + 1
        w = max(ward_counts, key=ward_counts.get)
        all_ward_polys.setdefault(w, []).append(piece)
        continue

    for region in regions.geoms:
        region_clipped = region.intersection(piece)
        if region_clipped.is_empty:
            continue
        ward = ''
        for _, row in stations_in.iterrows():
            if row.geometry and region_clipped.contains(row.geometry):
                sid = str(row['station_id']) if row['station_id'] else ''
                ward = ward_lookup.get(sid, row.get('ward', ''))
                break
        if not ward:
            ward = 'Unknown'
        all_ward_polys.setdefault(ward, []).append(region_clipped)

# Merge by ward
ward_records = []
for ward, geoms in all_ward_polys.items():
    merged = unary_union(geoms)
    # Clip to Okami boundary
    merged = merged.intersection(okami_boundary)
    area_km2 = round(merged.area * 111 * 111 * 0.96, 1)
    ward_records.append({'ward': ward, 'area_km2': area_km2, 'geometry': merged})

ward_gdf = gpd.GeoDataFrame(ward_records, crs='EPSG:4326')
print(f"\nCreated {len(ward_gdf)} ward polygons:")
for _, row in ward_gdf.iterrows():
    print(f"  {row['ward']}: {row['area_km2']} km²")

ward_gdf.to_file(output_path, driver='GPKG')
print(f"\nSaved to: {output_path}")
