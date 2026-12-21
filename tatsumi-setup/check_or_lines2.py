import geopandas as gpd
import sqlite3, sys, os
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\Okami City Netwrok.gpkg'

# List layers via sqlite
conn = sqlite3.connect(path)
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cursor.fetchall()]
print(f"Tables: {tables}")
for t in tables:
    if 'gpkg_' in t or 'rtree' in t or 'sqlite' in t:
        continue
    cursor.execute(f"PRAGMA table_info('{t}')")
    cols = [(r[1], r[2]) for r in cursor.fetchall()]
    cursor.execute(f"SELECT COUNT(*) FROM '{t}'")
    count = cursor.fetchone()[0]
    print(f"\n  {t}: {count} rows, columns: {cols}")
conn.close()

# Try reading with geopandas
import fiona
try:
    layers = fiona.listlayers(path)
    print(f"\nFiona layers: {layers}")
except:
    print("\nFiona not available, trying pyogrio...")
    try:
        import pyogrio
        layers = pyogrio.list_layers(path)
        print(f"Pyogrio layers: {layers}")
    except:
        print("Pyogrio not available either")

# Just try reading
for layer in ['Okami City Netwrok', 'Okami City Network', 'OR Lines', 'lines']:
    try:
        gdf = gpd.read_file(path, layer=layer)
        print(f"\n=== Layer: {layer} ===")
        print(f"  Rows: {len(gdf)}")
        print(f"  Columns: {gdf.columns.tolist()}")
        print(f"  CRS: {gdf.crs}")
        print(f"  Bounds: {gdf.total_bounds}")
        for _, row in gdf.iterrows():
            fields = {k: str(v)[:80] for k, v in row.items() if k != 'geometry'}
            geom = row.geometry
            if geom and geom.geom_type == 'LineString':
                coords = list(geom.coords)
                print(f"  {fields}")
                print(f"    LineString: {len(coords)} points, length ~{geom.length:.4f} deg")
                print(f"    First: {coords[0]}, Last: {coords[-1]}")
            elif geom and geom.geom_type == 'MultiLineString':
                print(f"  {fields}")
                print(f"    MultiLineString: {len(geom.geoms)} parts")
            else:
                print(f"  {fields}")
    except Exception as e:
        print(f"  {layer}: {e}")

# Try default read
try:
    gdf = gpd.read_file(path)
    print(f"\n=== Default layer ===")
    print(f"  Rows: {len(gdf)}")
    print(f"  Columns: {gdf.columns.tolist()}")
    print(f"  CRS: {gdf.crs}")
    print(f"  Bounds: {gdf.total_bounds}")
    for _, row in gdf.iterrows():
        fields = {k: str(v)[:80] for k, v in row.items() if k != 'geometry'}
        geom = row.geometry
        if geom and geom.geom_type == 'LineString':
            coords = list(geom.coords)
            length_deg = geom.length
            print(f"  {fields}")
            print(f"    LineString: {len(coords)} points, length ~{length_deg:.4f} deg (~{length_deg * 111:.0f} km)")
            print(f"    First: {coords[0]}, Last: {coords[-1]}")
        elif geom and geom.geom_type == 'MultiLineString':
            print(f"  {fields}")
            print(f"    MultiLineString: {len(geom.geoms)} parts")
            total_len = sum(g.length for g in geom.geoms)
            print(f"    Total length: ~{total_len:.4f} deg (~{total_len * 111:.0f} km)")
        else:
            print(f"  {fields}")
            print(f"    Geometry: {geom.geom_type if geom else 'None'}")
except Exception as e:
    print(f"\nDefault read error: {e}")
