import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

print("=== FIXING ===\n")

for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    # 1. "Minami" bare directional — Loop s13 + Okazaki s01 (same hub)
    if name == 'Minami' and line == 'OR Okami Loop Line' and seq == 13:
        stations.at[idx, 'name_en'] = 'Tsukasa-hama'
        stations.at[idx, 'name_jp'] = '司浜'
        print(f"  Loop s13: Minami -> Tsukasa-hama (司浜)")
    elif name == 'Minami' and line == 'OR Okazaki Line' and seq == 1:
        stations.at[idx, 'name_en'] = 'Tsukasa-hama'
        stations.at[idx, 'name_jp'] = '司浜'
        print(f"  Okazaki s01: Minami -> Tsukasa-hama (司浜)")
    
    # 2. "Okazaki-8" — has number
    elif 'Okazaki-8' in name:
        stations.at[idx, 'name_en'] = 'Sumire-zato'
        stations.at[idx, 'name_jp'] = '菫座'
        print(f"  Okazaki s25: {name} -> Sumire-zato (菫座)")
    
    # 3. Airport terminal — simplify
    elif 'Terminal 1' in name:
        stations.at[idx, 'name_en'] = 'Okami-Tobu Airport'
        stations.at[idx, 'name_jp'] = '岡見東部空港'
        print(f"  Tobu s03: {name} -> Okami-Tobu Airport (岡見東部空港)")

# Save
stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")

# Verify
print("\n=== VERIFY ===")
import re
issues = []
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if re.search(r'\d', name) and 'Airport' not in name:
        issues.append(f"  NUMBER: {line} s{seq:02d} {name}")
    if name in ['Higashi', 'Nishi', 'Minami', 'Kita']:
        issues.append(f"  BARE DIR: {line} s{seq:02d} {name}")
    if re.match(r'^[a-zA-Z]+-(Higashi|Nishi|Minami|Kita)$', name):
        issues.append(f"  BASE-DIR: {line} s{seq:02d} {name}")

if issues:
    for i in issues:
        print(i)
else:
    print("  No issues found!")
