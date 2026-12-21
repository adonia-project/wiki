import geopandas as gpd
import sys, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

for label, path, layer in [
    ('METRO', base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg', None),
    ('PRIVATE', base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', 'Private Railways Stations'),
    ('OR', base + r'\OR Railways\OR Stations v5b.gpkg', 'OR Stations'),
]:
    if layer:
        gdf = gpd.read_file(path, layer=layer)
    else:
        gdf = gpd.read_file(path)
    
    line_col = 'line_code' if 'line_code' in gdf.columns else 'line_name'
    
    # Check for same-name, same-line duplicates
    print(f"=== {label}: SAME NAME, SAME LINE DUPLICATES ===")
    
    line_name_groups = defaultdict(list)
    for idx, row in gdf.iterrows():
        name = str(row.get('name_en', '')).strip()
        ln = str(row.get(line_col, '')).strip()
        line_name_groups[(ln, name)].append({
            'idx': idx,
            'seq': row.get('sequence', ''),
            'name': name,
            'line': ln
        })
    
    found = False
    for (ln, name), stations in sorted(line_name_groups.items()):
        if len(stations) > 1:
            found = True
            print(f"\n  Line: {ln}  Name: '{name}'  ({len(stations)} stations)")
            for s in stations:
                seq = s['seq']
                print(f"    seq={seq}  idx={s['idx']}")
    
    if not found:
        print("  None found.\n")
    else:
        print()
