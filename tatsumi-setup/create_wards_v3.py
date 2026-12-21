import geopandas as gpd
import json, sys
from shapely.geometry import box
from shapely.ops import unary_union
sys.stdout.reconfigure(encoding='utf-8')

station_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

muni = gpd.read_file(muni_gpkg)
okami = muni[muni['Name'] == 'Okami'].geometry.iloc[0]
b = okami.bounds  # 158.078, -16.895, 158.371, -16.658

# Define ward boundaries as boxes: (min_lon, min_lat, max_lon, max_lat, ward_name)
# Rivers used as lat boundaries:
#   River 1 (Kashi): ~lat -16.73 (north boundary of islands)
#   River 0 (Koryu): ~lat -16.79 (between north/south islands)
#   River 2 (Kairyu): ~lat -16.82 (south boundary of islands)
# Carl's feedback: Minato where Shinjuku was (central, near port)
# Tama as full shape on Tamashima
# Don't split islands

wards = [
    # Mainland north (above River 1/Kashi, lat > -16.73)
    (158.078, -16.73, 158.13, -16.658, 'Sakura'),
    (158.13, -16.73, 158.20, -16.658, 'Kanda'),
    (158.20, -16.73, 158.371, -16.658, 'Kita'),

    # Mainland west (west of islands, lon < 158.15)
    (158.078, -16.85, 158.15, -16.73, 'Nishi'),

    # Tenkyo-jima (lat -16.73 to -16.755) — 2 wards, split at lon 158.22
    (158.15, -16.755, 158.22, -16.73, 'Nagata'),  # government, west
    (158.22, -16.755, 158.30, -16.73, 'Ueno'),    # parks, east

    # Mugishima (lat -16.755 to -16.775) — 2 wards, split at lon 158.22
    (158.15, -16.775, 158.22, -16.755, 'Sugamo'),  # traditional shopping, west
    (158.22, -16.775, 158.30, -16.755, 'Chuo'),     # commercial center, east

    # Nagashima (lat -16.775 to -16.795) — 2 wards, split at lon 158.22
    (158.15, -16.795, 158.22, -16.775, 'Aoi'),      # financial, west
    (158.22, -16.795, 158.30, -16.775, 'Minato'),   # port/waterfront, east (Carl said Minato here)

    # Tamashima (lat -16.795 to -16.82) — 3 wards
    (158.15, -16.82, 158.22, -16.795, 'Nakano'),    # cultural, west
    (158.22, -16.82, 158.30, -16.795, 'Tama'),      # modern commercial, center (full shape)
    (158.22, -16.82, 158.30, -16.795, 'Shibuya'),   # entertainment, east — wait, overlaps Tama

    # Actually, 3-way split of Tamashima: Nakano (W), Tama (C), Shibuya (E)
    # Redo: split at lon 158.20 and 158.26

    # Ryubi-jima (lat -16.82 to -16.85) — 1 ward (industrial, not split)
    (158.15, -16.85, 158.30, -16.82, 'Tatara'),

    # Mainland east (lon > 158.30)
    (158.30, -16.85, 158.371, -16.73, 'Higashi'),

    # Mainland south (lat < -16.85) — narrow strip, split for Shinjuku
    (158.078, -16.895, 158.25, -16.85, 'Minami'),
    (158.25, -16.895, 158.34, -16.85, 'Shinjuku'),
    (158.34, -16.895, 158.371, -16.85, 'Shinagawa'),
]

# Fix: remove the overlapping Shibuya entry, redo Tamashima 3-way
wards = [
    # Mainland north (above River 1/Kashi, lat > -16.73)
    (158.078, -16.73, 158.13, -16.658, 'Sakura'),
    (158.13, -16.73, 158.20, -16.658, 'Kanda'),
    (158.20, -16.73, 158.371, -16.658, 'Kita'),

    # Mainland west (west of islands, lon < 158.15)
    (158.078, -16.85, 158.15, -16.73, 'Nishi'),

    # Tenkyo-jima (lat -16.73 to -16.755) — split at lon 158.22
    (158.15, -16.755, 158.22, -16.73, 'Nagata'),
    (158.22, -16.755, 158.30, -16.73, 'Ueno'),

    # Mugishima (lat -16.755 to -16.775) — split at lon 158.22
    (158.15, -16.775, 158.22, -16.755, 'Sugamo'),
    (158.22, -16.775, 158.30, -16.755, 'Chuo'),

    # Nagashima (lat -16.775 to -16.795) — split at lon 158.22
    (158.15, -16.795, 158.22, -16.775, 'Aoi'),
    (158.22, -16.795, 158.30, -16.775, 'Minato'),  # Carl: Minato here (was Shinjuku)

    # Tamashima (lat -16.795 to -16.82) — 3-way split
    (158.15, -16.82, 158.20, -16.795, 'Nakano'),
    (158.20, -16.82, 158.26, -16.795, 'Tama'),     # full shape
    (158.26, -16.82, 158.30, -16.795, 'Shibuya'),

    # Ryubi-jima (lat -16.82 to -16.85) — not split
    (158.15, -16.85, 158.30, -16.82, 'Tatara'),

    # Mainland east (lon > 158.30)
    (158.30, -16.85, 158.371, -16.73, 'Higashi'),

    # Mainland south (lat < -16.85) — narrow strip, split for Shinjuku
    (158.078, -16.895, 158.25, -16.85, 'Minami'),
    (158.25, -16.895, 158.34, -16.85, 'Shinjuku'),
    (158.34, -16.895, 158.371, -16.85, 'Shinagawa'),
]

# Create polygons, clip to Okami boundary
ward_records = []
for min_lon, min_lat, max_lon, max_lat, name in wards:
    poly = box(min_lon, min_lat, max_lon, max_lat)
    clipped = poly.intersection(okami)
    if not clipped.is_empty and clipped.area > 0.000001:
        area_km2 = round(clipped.area * 111 * 111 * 0.96, 1)
        ward_records.append({'ward': name, 'area_km2': area_km2, 'geometry': clipped})

ward_gdf = gpd.GeoDataFrame(ward_records, crs='EPSG:4326')
print(f"Created {len(ward_gdf)} ward polygons:")
for _, row in ward_gdf.iterrows():
    print(f"  {row['ward']}: {row['area_km2']} km²")

# Check coverage
total = sum(r['area_km2'] for r in ward_records)
okami_area = round(okami.area * 111 * 111 * 0.96, 1)
print(f"\nTotal ward area: {total} km² (Okami: {okami_area} km²)")

ward_gdf.to_file(output_path, driver='GPKG')
print(f"Saved to: {output_path}")
