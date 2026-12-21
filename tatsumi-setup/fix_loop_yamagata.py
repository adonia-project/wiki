import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    if line == 'OR Okami Loop Line' and seq == 11:
        stations.at[idx, 'name_en'] = 'Okami-Yamagata'
        stations.at[idx, 'name_jp'] = '大紙山形'
        print(f"  Loop s11: {name} -> Okami-Yamagata (大紙山形)  [hub for subway Yamagata]")

# Check for duplicates
from collections import defaultdict
line_names = defaultdict(list)
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    name = str(row.get('name_en', '')).strip()
    line_names[line].append(name)

dupes = False
for line, names in line_names.items():
    seen = set()
    for n in names:
        if n in seen:
            if line == 'OR Minato Line' and n == 'Tobeguchi':
                pass
            else:
                print(f"  DUPLICATE: {line:40s}  {n}")
                dupes = True
        seen.add(n)
if not dupes:
    print("  No unexpected duplicates")

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
