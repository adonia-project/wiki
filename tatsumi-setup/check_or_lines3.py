import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\Okami City Netwrok.gpkg'

gdf = gpd.read_file(path, layer='Okami City Netwrok')
print(f"Rows: {len(gdf)}")
print(f"Columns: {gdf.columns.tolist()}")
print(f"CRS: {gdf.crs}")
print(f"Bounds: {gdf.total_bounds}")
print()

for idx, row in gdf.iterrows():
    name = str(row.get('Line Name', '')).strip()
    geom = row.geometry
    if geom and geom.geom_type == 'LineString':
        coords = list(geom.coords)
        length_deg = geom.length
        print(f"  [{idx}] {name}")
        print(f"    LineString: {len(coords)} points, length ~{length_deg:.4f} deg (~{length_deg * 111:.0f} km)")
        print(f"    Start: ({coords[0][0]:.4f}, {coords[0][1]:.4f})")
        print(f"    End:   ({coords[-1][0]:.4f}, {coords[-1][1]:.4f})")
    elif geom and geom.geom_type == 'MultiLineString':
        total_len = sum(g.length for g in geom.geoms)
        print(f"  [{idx}] {name}")
        print(f"    MultiLineString: {len(geom.geoms)} parts, total ~{total_deg:.4f} deg (~{total_len * 111:.0f} km)")
    else:
        print(f"  [{idx}] {name}: {geom.geom_type if geom else 'None'}")
