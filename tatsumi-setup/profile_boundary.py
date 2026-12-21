import geopandas as gpd, sys
from shapely.geometry import LineString
sys.stdout.reconfigure(encoding='utf-8')

muni = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg')
okami = muni[muni['Name'] == 'Okami'].geometry.iloc[0]

for lat in [-16.66, -16.68, -16.70, -16.72, -16.73, -16.74, -16.75, -16.76, -16.77, -16.78, -16.79, -16.80, -16.81, -16.82, -16.83, -16.84, -16.85, -16.86, -16.87, -16.88, -16.89]:
    line = LineString([(157.0, lat), (159.0, lat)])
    intersect = okami.intersection(line)
    if intersect.is_empty:
        print(f"  lat {lat}: empty")
    elif intersect.geom_type == 'LineString':
        c = list(intersect.coords)
        width = c[-1][0] - c[0][0]
        print(f"  lat {lat}: lon {c[0][0]:.3f}-{c[-1][0]:.3f} (width {width:.3f})")
    elif intersect.geom_type == 'MultiLineString':
        parts = []
        for p in intersect.geoms:
            c = list(p.coords)
            parts.append(f"{c[0][0]:.3f}-{c[-1][0]:.3f}")
        joined = "  ".join(parts)
        print(f"  lat {lat}: {len(intersect.geoms)} segments: {joined}")
