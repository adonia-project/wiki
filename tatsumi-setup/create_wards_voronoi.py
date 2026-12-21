import geopandas as gpd
import json, sys
from shapely.ops import voronoi_diagram, unary_union
from shapely.geometry import MultiPoint, Point
sys.stdout.reconfigure(encoding='utf-8')

muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

muni = gpd.read_file(muni_gpkg)
okami = muni[muni['Name'] == 'Okami'].geometry.iloc[0]

# Anchor stations for each ward — placed at the station that gives the ward its name
# For wards without a namesake station, use the most representative station
anchors = [
    ('Sakura',    -16.670, 158.093),   # M05 Sakura
    ('Kanda',     -16.695, 158.113),   # M07 Kanda Park
    ('Kita',      -16.717, 158.148),   # M10 Mizusawa (northern area)
    ('Nishi',     -16.719, 158.183),   # M13 Nishi-Kamiya
    ('Nagata',    -16.735, 158.215),   # M15 Hozumi-Oiwake (government)
    ('Chiyoda',   -16.741, 158.234),   # M19 Otemachi (was Ueno)
    ('Sugamo',    -16.731, 158.210),   # M14 Kamiya-cho (traditional shopping)
    ('Chuo',      -16.742, 158.240),   # M20 Okami Chuo
    ('Aoi',       -16.740, 158.224),   # M17 Aoi
    ('Minato',    -16.735, 158.327),   # M36 Nanko-guchi (south port)
    ('Nakano',    -16.733, 158.278),   # M28 Tamade (cultural)
    ('Tama',      -16.742, 158.272),   # M26 Tama Center
    ('Shibuya',   -16.728, 158.281),   # M29 Tokuyama Hondori (entertainment)
    ('Tatara',    -16.708, 158.143),   # M09 Tatara
    ('Higashi',   -16.714, 158.291),   # M31 Fukaebashi (eastern)
    ('Minami',    -16.765, 158.313),   # Z53 Minami Okami (southern)
    ('Shinjuku',  -16.747, 158.252),   # M22 Miyoshi-Nagashima (administrative)
    ('Shinagawa', -16.783, 158.370),   # M42 Okada area (SE, high-tech)
]

# Create Voronoi from anchor points
points = [Point(lon, lat) for name, lat, lon in anchors]
mp = MultiPoint(points)

print(f"Generating Voronoi from {len(points)} anchor points...")
regions = voronoi_diagram(mp, envelope=okami)
print(f"Generated {len(regions.geoms)} cells")

# Assign each cell to its anchor ward
ward_records = []
for region in regions.geoms:
    # Find which anchor point is inside this cell
    ward = 'Unknown'
    for name, lat, lon in anchors:
        pt = Point(lon, lat)
        if region.contains(pt):
            ward = name
            break

    # Clip to Okami boundary
    clipped = region.intersection(okami)
    if not clipped.is_empty and clipped.area > 0.000001:
        area_km2 = round(clipped.area * 111 * 111 * 0.96, 1)
        ward_records.append({'ward': ward, 'area_km2': area_km2, 'geometry': clipped})

ward_gdf = gpd.GeoDataFrame(ward_records, crs='EPSG:4326')
print(f"\nCreated {len(ward_gdf)} ward polygons:")
for _, row in ward_gdf.iterrows():
    print(f"  {row['ward']}: {row['area_km2']} km²")

total = sum(r['area_km2'] for r in ward_records)
okami_area = round(okami.area * 111 * 111 * 0.96, 1)
print(f"\nTotal: {total} km² (Okami: {okami_area} km²)")

ward_gdf.to_file(output_path, driver='GPKG')
print(f"Saved to: {output_path}")
