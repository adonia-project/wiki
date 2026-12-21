import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

print("=== COMPREHENSIVE NAME AUDIT ===\n")
print(f"  Total stations: {len(stations)}")
print(f"  Unique names: {len(stations['name_en'].unique())}")

# Check for problems
issues = []

for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    # Numbers in name (except airport terminals)
    if re.search(r'\d', name) and 'Airport' not in name and 'Terminal' not in name:
        issues.append(f"  NUMBER: {line} s{seq:02d} {name}")
    
    # Bare directional
    if name in ['Higashi', 'Nishi', 'Minami', 'Kita']:
        issues.append(f"  BARE DIR: {line} s{seq:02d} {name}")
    
    # Stray hyphens
    if '--' in name or name.startswith('-') or name.endswith('-'):
        issues.append(f"  HYPHEN: {line} s{seq:02d} {name}")
    
    # Repeated words
    parts = name.lower().split('-')
    if len(parts) >= 2:
        for i in range(len(parts)-1):
            if parts[i] == parts[i+1] and parts[i] != '':
                issues.append(f"  REPEATED: {line} s{seq:02d} {name}")
    
    # Direction-only suffix (Base-Direction where Direction is just the direction word)
    if re.match(r'^[A-Za-z]+-(Higashi|Nishi|Minami|Kita)$', name):
        # This is fine, but check if it's actually accurate
        pass

if issues:
    print(f"\n  ISSUES FOUND ({len(issues)}):")
    for i in issues:
        print(i)
else:
    print("\n  No issues found!")

# Print complete list by line
print("\n=== ALL STATIONS BY LINE ===\n")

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
        print(f"  {hub} s{seq:02d}  {name_en:30s}  {name_jp}")
    print()
