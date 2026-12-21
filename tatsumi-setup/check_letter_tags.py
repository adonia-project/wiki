import geopandas as gpd, pandas as pd, sys, re, os
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Find Metro file
metro_path = None
for root, dirs, files in os.walk(base):
    for f in files:
        if 'metro' in f.lower() and f.endswith('.gpkg') and 'station' in f.lower():
            metro_path = os.path.join(root, f)
            break
    if metro_path:
        break

paths = {
    'OR': base + r'\OR Railways\OR Stations v5c.gpkg',
    'Private': base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg',
}
if metro_path:
    paths['Metro'] = metro_path

tag_pattern = re.compile(r'\([A-Z]\)')

for label, path in paths.items():
    if not os.path.exists(path):
        print(f"{label}: file not found at {path}")
        continue
    gdf = gpd.read_file(path)
    print(f"\n=== {label} ({len(gdf)} stations) ===")
    
    # Find stations with (X) tags
    tagged = gdf[gdf['name_en'].apply(lambda x: bool(tag_pattern.search(str(x))) if pd.notna(x) else False)]
    print(f"Stations with (X) tags: {len(tagged)}")
    for _, r in tagged.iterrows():
        print(f"  {r['name_en']:<35s}  line={r.get('line_name', 'N/A')}")

    # Find hub stations without tags
    if 'is_hub' in gdf.columns:
        hubs = gdf[gdf['is_hub'] == 1]
        hubs_no_tag = hubs[hubs['name_en'].apply(lambda x: not bool(tag_pattern.search(str(x))) if pd.notna(x) else True)]
        print(f"\nHub stations WITHOUT (X) tags: {len(hubs_no_tag)}")
        for _, r in hubs_no_tag.iterrows():
            print(f"  {r['name_en']:<35s}  line={r.get('line_name', 'N/A')}")

    # Check hub_info for line letter references
    if 'hub_info' in gdf.columns:
        hub_info_stations = gdf[gdf['hub_info'].notna() & (gdf['hub_info'] != '')]
        print(f"\nStations with hub_info: {len(hub_info_stations)}")
        for _, r in hub_info_stations.head(20).iterrows():
            has_tag = bool(tag_pattern.search(str(r['name_en'])))
            print(f"  {r['name_en']:<35s}  hub_info={str(r['hub_info']):<45s}  has_tag={has_tag}")
