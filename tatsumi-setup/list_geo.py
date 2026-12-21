import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

lakes = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\LAKES NOT STALE.gpkg')
rivers = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\RIVERS NOT STALE.gpkg')

print("=== ALL LAKES ===")
for _, r in lakes.iterrows():
    name = str(r.get('name', '')).strip()
    kanji = str(r.get('kanji', '')).strip()
    near = str(r.get('nearest_city', '')).strip()
    print(f"  {name:25s}  {kanji:15s}  near {near}")

print(f"\n=== ALL RIVERS ===")
for _, r in rivers.iterrows():
    name = str(r.get('name', '')).strip()
    kanji = str(r.get('kanji', '')).strip()
    near = str(r.get('nearest_city', '')).strip()
    print(f"  {name:25s}  {kanji:15s}  near {near}")
