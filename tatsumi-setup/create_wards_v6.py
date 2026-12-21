import geopandas as gpd
import json, sys
from shapely.geometry import box
sys.stdout.reconfigure(encoding='utf-8')

muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

muni = gpd.read_file(muni_gpkg)
okami = muni[muni['Name'] == 'Okami'].geometry.iloc[0]

# Ward boundaries based on actual Okami polygon shape
# Key channels: lat -16.76 (major horizontal), lon 158.18-158.19 (vertical, separates western arm)
# Ueno renamed to Chiyoda per Carl's suggestion
wards = [
    # Western arm (separated by channel at lon 158.18-158.19)
    (158.078, -16.76, 158.19, -16.658, 'Nishi'),      # western residential, full western arm

    # Northern landmass (above channel at lat -16.76)
    (158.19, -16.73, 158.24, -16.658, 'Sakura'),       # NW
    (158.24, -16.73, 158.30, -16.658, 'Kanda'),        # N central
    (158.30, -16.73, 158.371, -16.658, 'Kita'),        # NE

    # Central body (lat -16.73 to -16.82, lon 158.19-158.33)
    # Islands not split — each row is one island zone
    (158.19, -16.765, 158.33, -16.73, 'Nagata'),       # Tenkyo-jima (government) — full width, not split
    (158.19, -16.795, 158.33, -16.765, 'Chiyoda'),     # Mugishima (was Ueno) — full width
    (158.19, -16.82, 158.33, -16.795, 'Sugamo'),       # Nagashima — full width

    # Tamashima zone (lat -16.82 to -16.85) — 3 wards
    (158.19, -16.85, 158.24, -16.82, 'Nakano'),        # W
    (158.24, -16.85, 158.29, -16.82, 'Tama'),          # C (full shape)
    (158.29, -16.85, 158.33, -16.82, 'Shibuya'),       # E

    # Ryubi-jima (lat -16.85 to -16.895) — not split, one ward
    (158.22, -16.895, 158.371, -16.85, 'Tatara'),      # industrial, full width

    # Mainland east (lon > 158.33, lat -16.73 to -16.85)
    (158.33, -16.85, 158.371, -16.73, 'Higashi'),

    # Port/financial areas — Minato near port (central, Carl's request)
    # Place Minato on the east side of the central body, near the water
    (158.28, -16.795, 158.33, -16.765, 'Minato'),       # port/waterfront, between Chiyoda and Sugamo on E side

    # Mainland south (narrow strip at bottom)
    (158.22, -16.895, 158.28, -16.85, 'Minami'),
    (158.28, -16.895, 158.34, -16.85, 'Shinjuku'),
    (158.34, -16.895, 158.371, -16.85, 'Shinagawa'),

    # Chuo and Aoi — need to fit somewhere
    # Chuo: commercial center — put on the central body, overlapping with... hmm
]

# Problem: I have 18 wards but some overlap. Let me restructure.
# The actual landmass has limited space. Let me be more careful.

# Based on the profile:
# North (lat -16.66 to -16.76): wide, lon 158.08-158.32
#   - Western arm (lon 158.08-158.18): Nishi
#   - Main north (lon 158.18-158.32): Sakura, Kanda, Kita
# Central (lat -16.76 to -16.82, lon 158.19-158.33): islands
# South (lat -16.82 to -16.89, lon 158.22-158.37): narrow

wards = [
    # Western arm (above channel at lat -16.76, west of channel at lon 158.18)
    (158.078, -16.76, 158.19, -16.658, 'Nishi'),

    # Northern landmass (above lat -16.73, east of western arm)
    (158.19, -16.73, 158.24, -16.658, 'Sakura'),
    (158.24, -16.73, 158.30, -16.658, 'Kanda'),
    (158.30, -16.73, 158.371, -16.658, 'Kita'),

    # Island zone 1 (lat -16.73 to -16.765) — Nagata (government)
    (158.19, -16.765, 158.26, -16.73, 'Nagata'),
    (158.26, -16.765, 158.33, -16.73, 'Chiyoda'),      # was Ueno

    # Island zone 2 (lat -16.765 to -16.795) — Sugamo + Chuo
    (158.19, -16.795, 158.26, -16.765, 'Sugamo'),      # traditional shopping, W
    (158.26, -16.795, 158.33, -16.765, 'Chuo'),        # commercial center, E

    # Island zone 3 (lat -16.795 to -16.82) — Aoi + Minato
    (158.19, -16.82, 158.26, -16.795, 'Aoi'),          # financial, W
    (158.26, -16.82, 158.33, -16.795, 'Minato'),       # port, E (Carl's request)

    # Tamashima (lat -16.82 to -16.85) — 3 wards
    (158.19, -16.85, 158.24, -16.82, 'Nakano'),
    (158.24, -16.85, 158.29, -16.82, 'Tama'),
    (158.29, -16.85, 158.33, -16.82, 'Shibuya'),

    # South (lat -16.85 to -16.895) — split 4 ways
    (158.22, -16.895, 158.27, -16.85, 'Minami'),
    (158.27, -16.895, 158.32, -16.85, 'Tatara'),
    (158.32, -16.895, 158.371, -16.85, 'Shinagawa'),

    # Mainland east (lon > 158.33)
    (158.33, -16.82, 158.371, -16.73, 'Higashi'),

    # Shinjuku — east side, between Higashi and Tatara (no overlap with Tama/Shibuya)
    (158.33, -16.85, 158.371, -16.82, 'Shinjuku'),
]

# Create and clip
ward_records = []
for ml, mlat, mxl, mxlat, name in wards:
    poly = box(ml, mlat, mxl, mxlat)
    clipped = poly.intersection(okami)
    if not clipped.is_empty and clipped.area > 0.000001:
        area_km2 = round(clipped.area * 111 * 111 * 0.96, 1)
        ward_records.append({'ward': name, 'area_km2': area_km2, 'geometry': clipped})

ward_gdf = gpd.GeoDataFrame(ward_records, crs='EPSG:4326')
print(f"Created {len(ward_gdf)} ward polygons:")
for _, row in ward_gdf.iterrows():
    print(f"  {row['ward']}: {row['area_km2']} km²")

total = sum(r['area_km2'] for r in ward_records)
okami_area = round(okami.area * 111 * 111 * 0.96, 1)
print(f"\nTotal: {total} km² (Okami: {okami_area} km²)")

ward_gdf.to_file(output_path, driver='GPKG')
print(f"Saved to: {output_path}")
