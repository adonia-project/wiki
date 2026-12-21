import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Fix the duplicate: find the Okazaki Line s10 (was renamed to Satsuki-dani)
# but s09 was already renamed to Satsuki-dani earlier. Change s10 to something else.
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if line == 'OR Okazaki Line' and seq == 10:
        stations.at[idx, 'name_en'] = 'Aki-tani'
        stations.at[idx, 'name_jp'] = '秋谷'
        print(f"  Fixed duplicate: Okazaki s10 -> Aki-tani (秋谷)")

# Verify no more duplicates
from collections import defaultdict
line_names = defaultdict(list)
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    name = str(row.get('name_en', '')).strip()
    line_names[line].append(name)

dupes_found = False
for line, names in line_names.items():
    seen = set()
    for n in names:
        if n in seen:
            print(f"  DUPLICATE: {line:40s}  {n}")
            dupes_found = True
        seen.add(n)
if not dupes_found:
    print("  No duplicates on any line")

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
