import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

unnamed = 0
named = 0
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Station OR-' in name or not name:
        unnamed += 1
    else:
        named += 1

print(f"Named: {named}")
print(f"Unnamed: {unnamed}")
print(f"Total: {len(stations)}")

# Show which lines have the most unnamed
from collections import defaultdict
line_counts = defaultdict(lambda: {'named': 0, 'unnamed': 0})
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    name = str(row.get('name_en', '')).strip()
    if 'Station OR-' in name or not name:
        line_counts[line]['unnamed'] += 1
    else:
        line_counts[line]['named'] += 1

print("\n=== BY LINE ===")
for line in sorted(line_counts.keys()):
    c = line_counts[line]
    print(f"  {line:40s}  named={c['named']:3d}  unnamed={c['unnamed']:3d}")
