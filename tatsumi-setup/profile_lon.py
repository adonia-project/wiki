import geopandas as gpd, sys
from shapely.geometry import LineString
sys.stdout.reconfigure(encoding='utf-8')

muni = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg')
okami = muni[muni['Name'] == 'Okami'].geometry.iloc[0]

# Profile at different longitudes to find vertical channels
for lon in [158.10, 158.12, 158.14, 158.15, 158.16, 158.17, 158.18, 158.19, 158.20, 158.21, 158.22, 158.23, 158.24, 158.25, 158.26, 158.27, 158.28, 158.29, 158.30, 158.31, 158.32, 158.33, 158.34, 158.35]:
    line = LineString([(lon, -16.60), (lon, -16.95)])
    intersect = okami.intersection(line)
    if intersect.is_empty:
        print(f"  lon {lon}: empty")
    elif intersect.geom_type == 'LineString':
        c = list(intersect.coords)
        print(f"  lon {lon}: lat {c[0][1]:.3f}-{c[-1][1]:.3f} (height {c[-1][1]-c[0][1]:.3f})")
    elif intersect.geom_type == 'MultiLineString':
        parts = []
        for p in intersect.geoms:
            c = list(p.coords)
            parts.append(f"{c[0][1]:.3f}-{c[-1][1]:.3f}")
        joined = "  ".join(parts)
        print(f"  lon {lon}: {len(intersect.geoms)} segments: {joined}")
