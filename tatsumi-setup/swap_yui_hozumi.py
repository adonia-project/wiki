import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Find both stations
print("=== CURRENT STATE ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Yui-tani' in name or 'Hozumi-Oiwake' in name or 'Yui-Tani' in name:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        kanji = str(row.get('name_jp', '')).strip()
        pt = row.geometry
        print(f"  {line:40s} s{seq:02d}  {name:20s}  {kanji:16s}  ({pt.x:.4f}, {pt.y:.4f})")

# Swap
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    if name == 'Yui-tani' or name == 'Yui-Tani':
        stations.at[idx, 'name_en'] = 'Hozumi-Oiwake'
        stations.at[idx, 'name_jp'] = '穂積追分'
        print(f"\n  {line} s{seq:02d}: Yui-tani -> Hozumi-Oiwake (穂積追分)")
    elif name == 'Hozumi-Oiwake':
        stations.at[idx, 'name_en'] = 'Yui-tani'
        stations.at[idx, 'name_jp'] = '結谷'
        print(f"  {line} s{seq:02d}: Hozumi-Oiwake -> Yui-tani (結谷)")

print("\n=== AFTER SWAP ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Yui-tani' in name or 'Hozumi-Oiwake' in name or 'Yui-Tani' in name:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        kanji = str(row.get('name_jp', '')).strip()
        pt = row.geometry
        print(f"  {line:40s} s{seq:02d}  {name:20s}  {kanji:16s}  ({pt.x:.4f}, {pt.y:.4f})")

# Duplicate check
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
            print(f"\n  DUPLICATE: {line:40s}  {n}")
            dupes = True
        seen.add(n)
if not dupes:
    print("\n  No duplicates on any line")

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
