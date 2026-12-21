import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

# === STEP 1: Re-apply Carl's specific changes ===
print("=== RE-APPLYING CARL'S SPECIFIC CHANGES ===\n")

specific_changes = {
    'Saitama-saki': 'Ame-ko',
    'Murakami-yama': 'Shimohoo-ko',
    'Oyodo-minami': 'Yuki-ko',
    'Akita-machi': 'Shimokuri-ko',
    'Fukuroi-minami': 'Fukuroi',
    'Takaoka-zato': 'Kasumi-ko',
    'Chofu-mura': 'Fujisato',
    'Akita-cho': 'Minami-Akita',
    'Akita-kita': 'Takasugi',
    'Noshiro-shi': 'Nishi-Yokote',
    'Kanra-hara': 'Yokote-shi',
    'Takerubo-saki': 'Tarekubo',
    'Tabata-no': 'Tabata',
}

# Also handle any that were overwritten by rename_priority
# Check current names and map them
additional_overwrites = {
    'Akita-Nishi': 'Shimokuri-ko',  # was Shimokuri-ko, got overwritten to Akita-Nishi
    'Noshiro-shi': 'Nishi-Yokote',  # already in specific_changes
}

for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    changes = {**specific_changes, **additional_overwrites}
    if name in changes:
        new_name = changes[name]
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:45s} s{seq:02d}  {name:25s} -> {new_name}")
        stations.at[idx, 'name_en'] = new_name

# === STEP 2: Simplify -shi, -cho, -machi, -hara, -no, etc. ===
# Strip suffix where the base name is unique
# Keep: directional (Kita/Minami/Higashi/Nishi), -ko (lake), Hon- prefix
# Strip: -shi, -cho, -machi, -hara, -no, -sawa, -ba, -tsu, etc.

print("\n=== SIMPLIFYING NAMES ===\n")

strip_suffixes = [
    '-shi', '-cho', '-machi', '-hara', '-no', '-sawa', '-ba', '-tsu',
    '-kuchi', '-zato', '-go', '-mura', '-saki', '-yama', '-mori',
    '-oka', '-bashi', '-gawa', '-tani', '-ura', '-minato',
    '-shita', '-ue', '-naka', '-da',
]

used_names = set(stations['name_en'].tolist())
stripped = 0

for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    
    # Skip Hon- prefix (meaningful)
    if name.startswith('Hon-'):
        continue
    
    # Skip directional (already verified)
    if re.match(r'^.+-(Kita|Minami|Higashi|Nishi)$', name):
        continue
    
    # Skip -ko (lake names, Carl's specific changes)
    if name.endswith('-ko'):
        continue
    
    # Skip peak names
    if 'dake' in name or name.endswith('yama'):
        continue
    
    # Skip Carl's specific changes
    carl_names = set(specific_changes.values()) | set(additional_overwrites.values())
    if name in carl_names:
        continue
    
    # Try to strip suffix
    for suf in strip_suffixes:
        if name.endswith(suf) and len(name) > len(suf) + 3:
            base = name[:-len(suf)]
            if base not in used_names and len(base) >= 3:
                stations.at[idx, 'name_en'] = base
                used_names.add(base)
                stripped += 1
                break

print(f"  Stripped {stripped} suffixes")

# === STEP 3: Check for duplicates ===
import math
def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
print(f"\n  Duplicates: {len(dups)}")
for n, c in dups.items():
    rows = stations[stations['name_en'] == n]
    pts = [(r, r.geometry) for _, r in rows.iterrows()]
    if len(pts) >= 2:
        d = dist_km(pts[0][1], pts[1][1])
        print(f"    {n} ({c}x, {d:.2f}km apart)")

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\n  Saved to {stations_path}")

# Print full list
print("\n=== FULL STATION LIST ===\n")
from collections import defaultdict
lines = defaultdict(list)
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    lines[line].append((seq, row))

for line in sorted(lines.keys()):
    entries = sorted(lines[line], key=lambda x: x[0])
    print(f"--- {line} ({len(entries)}) ---")
    for seq, row in entries:
        name = str(row.get('name_en', '')).strip()
        hub = '*' if row.get('is_hub') else ' '
        print(f"  {hub} s{seq:02d}  {name}")
    print()
