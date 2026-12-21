import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg'

layers = gpd.list_layers(path)
print(f"=== LAYERS ===\n  {list(layers['name'])}")

for layer_name in layers['name']:
    gdf = gpd.read_file(path, layer=layer_name)
    print(f"\n=== LAYER: {layer_name} ===")
    print(f"  Features: {len(gdf)}")
    print(f"  Columns: {list(gdf.columns)}")
    print(f"  CRS: {gdf.crs}")
    
    for idx, row in gdf.iterrows():
        print(f"\n  --- Feature {idx} ---")
        for col in gdf.columns:
            if col == 'geometry':
                geom = row[col]
                print(f"    {col}: {geom.geom_type}")
                if geom.geom_type == 'LineString':
                    coords = list(geom.coords)
                    print(f"      Vertices: {len(coords)}")
                    print(f"      Start: ({coords[0][0]:.4f}, {coords[0][1]:.4f})")
                    print(f"      End:   ({coords[-1][0]:.4f}, {coords[-1][1]:.4f})")
                    # Length
                    import math
                    length = 0
                    for i in range(len(coords)-1):
                        dx = (coords[i+1][0] - coords[i][0]) * 106.5
                        dy = (coords[i+1][1] - coords[i][1]) * 111.0
                        length += math.sqrt(dx**2 + dy**2)
                    print(f"      Length: ~{length:.1f}km")
                elif geom.geom_type == 'Point':
                    print(f"      ({geom.x:.4f}, {geom.y:.4f})")
            else:
                print(f"    {col}: {row[col]}")
