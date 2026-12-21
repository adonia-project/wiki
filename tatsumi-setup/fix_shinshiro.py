import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Rename the 4 directional Shinshiro stations
# Keep: Okazaki s12 "Shinshiro" (the main hub) and Ishite s15 "Shinshiro" (same hub, different line)
# Rename: Okazaki s10, s13, s14, s15

renames = {
    # (line_name, sequence): (new_name_en, new_name_jp)
    ('OR Okazaki Line', 10): ('Satsuki-dani', '皐月谷'),     # was Minami-Shinshiro
    ('OR Okazaki Line', 13): ('Tsukasa-oka', '司岡'),         # was Shinshiro-Minami
    ('OR Okazaki Line', 14): ('Hotaru-mori', '蛍森'),         # was Shinshiro-Kita
    ('OR Okazaki Line', 15): ('Kotomi-sawa', '琴美沢'),        # was Shinshiro-Higashi
}

for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    key = (line, seq)
    if key in renames:
        old_name = str(row.get('name_en', '')).strip()
        new_name, new_kanji = renames[key]
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  {line:40s} s{seq:02d}  {old_name:30s} -> {new_name:20s} ({new_kanji})")

# Verify: list all remaining Shinshiro stations
print("\n=== REMAINING SHINSHIRO STATIONS ===")
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'shinshiro' in name.lower():
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:40s} s{seq:02d}  {name}")

# Verify no duplicate names on the same line
print("\n=== DUPLICATE CHECK (same line) ===")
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

# Save
stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved to: {path}")
print(f"  {len(stations)} stations")
