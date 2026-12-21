import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Check what's in the various GPKG files
files = [
    r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg',
    r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01.gpkg',
    r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\Metro Lines.gpkg',
    r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Train Lines.gpkg',
    r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\SHIT.gpkg',
    r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Shinkansen Stations.gpkg',
]

for f in files:
    print(f"\n=== {f.split(chr(92))[-1]} ===")
    try:
        layers = gpd.list_layers(f)
        print(f"  Layers: {list(layers['name'])}")
        for layer_name in layers['name']:
            gdf = gpd.read_file(f, layer=layer_name)
            print(f"  Layer '{layer_name}': {len(gdf)} features, columns: {list(gdf.columns)}")
            if len(gdf) > 0:
                # Show first few rows
                for col in gdf.columns:
                    if col != 'geometry':
                        vals = gdf[col].head(5).tolist()
                        print(f"    {col}: {vals}")
    except Exception as e:
        print(f"  Error: {e}")
