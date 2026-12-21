import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

# Print all stations by line
from collections import defaultdict
lines = defaultdict(list)
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    lines[line].append((seq, row))

for line in sorted(lines.keys()):
    entries = sorted(lines[line], key=lambda x: x[0])
    print(f"--- {line} ({len(entries)} stations) ---")
    for seq, row in entries:
        name_en = str(row.get('name_en', '')).strip()
        name_jp = str(row.get('name_jp', '')).strip()
        hub = '*' if row.get('is_hub') else ' '
        print(f"  {hub} s{seq:02d}  {name_en}")
    print()
