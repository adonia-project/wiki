import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

# === STEP 1: Apply Carl's specific changes ===
print("=== STEP 1: SPECIFIC CHANGES ===\n")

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

for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name in specific_changes:
        new_name = specific_changes[name]
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:45s} s{seq:02d}  {name:25s} -> {new_name}")
        stations.at[idx, 'name_en'] = new_name

# === STEP 2: Strip unnecessary suffixes ===
# Real Japanese stations: just the place name, no -cho, -machi, -hara, -no, etc.
# Only keep suffixes that are meaningful: -shi (city), -ko (lake), directional
# Strip: -cho, -machi, -hara, -no, -sawa, -ki, -ba, -tsu, -kuchi, -zato, -go, -mura, -saki, -yama, -mori, -oka, -bashi, -gawa, -tani, -ura, -minato, -shita, -ue, -naka

print("\n=== STEP 2: STRIPPING UNNECESSARY SUFFIXES ===\n")

# Suffixes to strip (just use the base place name)
# But DON'T strip: -shi, -ko (lake), directional (Kita/Minami/Higashi/Nishi), Hon- prefix
# Also don't strip if the base name would be too short (< 3 chars) or a duplicate

strip_suffixes = [
    '-cho', '-machi', '-hara', '-no', '-sawa', '-ki', '-ba', '-tsu',
    '-kuchi', '-zato', '-go', '-mura', '-saki', '-yama', '-mori',
    '-oka', '-bashi', '-gawa', '-tani', '-ura', '-minato',
    '-shita', '-ue', '-naka', '-da',
]

# Don't strip these — they're meaningful
keep_suffixes = ['-shi', '-ko', '-minami', '-kita', '-higashi', '-nishi']

# Get all current names to check for duplicates
all_names = stations['name_en'].tolist()
used_names = set(all_names)

stripped = 0
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    
    # Skip if already renamed by Carl's specific changes
    if name in specific_changes.values():
        continue
    
    # Skip if has Hon- prefix (meaningful)
    if name.startswith('Hon-'):
        continue
    
    # Skip if has directional suffix (already verified)
    if re.match(r'^.+-(Kita|Minami|Higashi|Nishi)$', name):
        continue
    
    # Skip if has -shi or -ko (lake) suffix
    if name.endswith('-shi') or name.endswith('-ko'):
        continue
    
    # Skip peak names (already geographic)
    # Check if name contains "dake" or "yama" as part of a peak name
    if 'dake' in name or name.endswith('yama'):
        continue
    
    # Try to strip suffix
    for suf in strip_suffixes:
        if name.endswith(suf) and len(name) > len(suf) + 3:
            base = name[:-len(suf)]
            # Check if base is unique
            if base not in used_names and len(base) >= 3:
                line = str(row.get('line_name', '')).strip()
                seq = int(row.get('sequence', 0))
                # Only strip for non-hub stations
                stations.at[idx, 'name_en'] = base
                used_names.add(base)
                stripped += 1
                break

print(f"  Stripped suffixes from {stripped} stations")

# === STEP 3: Check for duplicates ===
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
print(f"\n  Duplicates: {len(dups)}")
for n, c in dups.items():
    rows = stations[stations['name_en'] == n]
    import math
    pts = [(r, r.geometry) for _, r in rows.iterrows()]
    if len(pts) >= 2:
        dx = (pts[0][1].x - pts[1][1].x) * 106.5
        dy = (pts[0][1].y - pts[1][1].y) * 111.0
        d = math.sqrt(dx**2 + dy**2)
        print(f"    {n} ({c}x, {d:.2f}km apart)")
        for r, pt in pts:
            print(f"      {r['line_name']} s{r['sequence']}")

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\n  Saved to {stations_path}")

# Print a sample to show the improvement
print("\n=== SAMPLE AFTER CHANGES ===\n")
from collections import defaultdict
lines = defaultdict(list)
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    lines[line].append((seq, row))

for line in sorted(lines.keys())[:3]:
    entries = sorted(lines[line], key=lambda x: x[0])
    print(f"--- {line} ({len(entries)} stations) ---")
    for seq, row in entries:
        name = str(row.get('name_en', '')).strip()
        hub = '*' if row.get('is_hub') else ' '
        print(f"  {hub} s{seq:02d}  {name}")
    print()
