import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

# Check layers using pyogrio
import pyogrio
layers = pyogrio.list_layers(path)
print(f"Layers:\n{layers}")

# Read the correct layer
for layer_name in layers['layer_name']:
    print(f"\n=== Layer: {layer_name} ===")
    gdf = gpd.read_file(path, layer=layer_name)
    for _, row in gdf.iterrows():
        lc = str(row.get('letter code', '')).strip()
        print(f"  id={str(row.get('line_id','')):2s}  {lc}  '{row.get('Name','')}'  {row.get('line_color','')}")
