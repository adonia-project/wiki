import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')
print(f"Station count: {len(stations)}")

# Check for duplicates by fid
fids = stations.index.tolist()
print(f"Index range: {min(fids)} to {max(fids)}")
print(f"Unique indices: {len(set(fids))}")

# Check by line
from collections import Counter
line_counts = Counter()
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    line_counts[line] += 1

print("\n=== BY LINE ===")
for line, count in sorted(line_counts.items()):
    print(f"  {line:40s}  {count:3d}")
print(f"  TOTAL: {sum(line_counts.values())}")
