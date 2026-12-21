import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Rename Kitaakita -> Mizu-ko
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Kitaakita':
        stations.at[idx, 'name_en'] = 'Mizu-ko'
        stations.at[idx, 'name_jp'] = '水湖'
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line} s{seq:02d}: Kitaakita -> Mizu-ko (水湖)")

# Verify no duplicates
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
