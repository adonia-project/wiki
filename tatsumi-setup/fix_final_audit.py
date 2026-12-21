import geopandas as gpd
import sys, random
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

creative_pool = [
    ('Tsukimi-ura', '月見浦'), ('Koharu-mori', '小春森'), ('Rin-toge', '林峠'),
    ('Sana-tani', '佐奈谷'), ('Yui-saki', '結崎'), ('Mizuki-go', '水月郷'),
    ('Hotaru-hara', '蛍原'), ('Sumire-oka', '菫岡'), ('Botan-no', '牡丹野'),
    ('Kiku-hama', '菊浜'), ('Nanami-tani', '七海谷'), ('Satsuki-ba', '皐月場'),
    ('Kotomi-zato', '琴美座'), ('Wakaba-ki', '若葉木'),
    ('Shinon-oka', '紫苑岡'), ('Hoshi-tani', '星谷'), ('Sora-dani', '空谷'),
    ('Yui-mori', '結森'), ('Azumi-bashi', '安住橋'),
    ('Nagi-hama', '凪浜'), ('Takumi-ba', '匠場'), ('Akira-zato', '明座'),
    ('Hana-dani', '花谷'), ('Aki-saki', '秋崎'), ('Tsukasa-hara', '司原'),
    ('Koharu-tani', '小春谷'), ('Rin-oka', '林岡'), ('Sana-bashi', '佐奈橋'),
    ('Mizuki-no', '水月野'), ('Hotaru-zato', '蛍座'),
    ('Botan-ki', '牡丹木'), ('Kiku-hara', '菊原'), ('Nanami-no', '七海野'),
    ('Kotomi-ba', '琴美場'), ('Kagami-tani', '鏡谷'),
    ('Wakaba-hara', '若葉原'), ('Shinon-mori', '紫苑森'), ('Hoshi-bashi', '星橋'),
    ('Sora-zato', '空座'), ('Azumi-tani', '安住谷'),
    ('Riku-hara', '陸原'), ('Nagi-oka', '凪岡'), ('Takumi-saki', '匠崎'),
    ('Akira-hama', '明浜'), ('Hana-saki', '花崎'), ('Aki-mori', '秋森'),
    ('Tsukasa-bashi', '司橋'), ('Koharu-hama', '小春浜'), ('Rin-hara', '林原'),
    ('Sana-mori', '佐奈森'), ('Yui-sawa', '結沢'),
    ('Hotaru-no', '蛍野'), ('Sumire-zato', '菫座'), ('Botan-tani', '牡丹谷'),
    ('Kiku-dani', '菊谷'), ('Nanami-bashi', '七海橋'),
    ('Kotomi-dani', '琴美谷'), ('Kagami-no', '鏡野'),
    ('Shinon-hara', '紫苑原'), ('Hoshi-sawa', '星沢'), ('Sora-hara', '空原'),
    ('Yui-oka', '結岡'), ('Azumi-oka', '安住岡'),
    ('Nagi-saki', '凪崎'), ('Takumi-tani', '匠谷'), ('Akira-ki', '明木'),
    ('Hana-mori', '花森'), ('Aki-bashi', '秋橋'), ('Tsukasa-yama', '司山'),
    ('Koharu-sawa', '小春沢'), ('Rin-tani', '林谷'), ('Sana-hara', '佐奈原'),
    ('Yui-hama', '結浜'), ('Mizuki-zato', '水月座'),
    ('Sumire-no', '菫野'), ('Botan-oka', '牡丹岡'),
    ('Nanami-oka', '七海岡'), ('Kotomi-hara', '琴美原'),
    ('Kagami-hama', '鏡浜'), ('Shinon-tani', '紫苑谷'),
    ('Hoshi-zato', '星座'), ('Sora-mori', '空森'),
    ('Azumi-hara', '安住原'), ('Riku-no', '陸野'),
    ('Takumi-hara', '匠原'), ('Akira-tani', '明谷'),
    ('Hana-yama', '花山'), ('Aki-oka', '秋岡'),
    ('Tsukasa-hama', '司浜'), ('Koharu-oka', '小春岡'),
    ('Tsubaki-ura', '椿浦'), ('Tsubaki-no', '椿野'),
    ('Tsubaki-sawa', '椿沢'), ('Tsubaki-hama', '椿浜'),
    ('Tsubaki-ki', '椿木'), ('Tsubaki-dori', '椿通'),
    ('Tsubaki-zato', '椿座'), ('Tsubaki-guchi', '椿口'),
]

random.seed(4444)
used = set()
for _, row in stations.iterrows():
    used.add(str(row.get('name_en', '')).strip())

def get_creative():
    for _ in range(500):
        name, kanji = random.choice(creative_pool)
        if name not in used:
            used.add(name)
            return name, kanji
    return None, None

print("=== FIXING ISSUES ===\n")

# 1. "Minami" (Loop s13 / Okazaki s01) — bare directional, convergence hub
#    These are the same station (hub). Need a proper name.
#    It's on the Minami ward area. Let me use a creative name.
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    if name == 'Minami' and line == 'OR Okami Loop Line' and seq == 13:
        # This is a hub — convergence of Loop and Okazaki Line
        # Use a creative name for both
        new_name, new_kanji = get_creative()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  Loop s13: Minami -> {new_name} ({new_kanji})")
        # Use same name for Okazaki s01
        shared_name = new_name
        shared_kanji = new_kanji
    
    elif name == 'Minami' and line == 'OR Okazaki Line' and seq == 1:
        # Same station as Loop s13 — use same name
        # Need to find what we named the Loop s13
        pass

# Re-read to get the Loop s13 name we just set
loop13_name = None
loop13_kanji = None
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if line == 'OR Okami Loop Line' and seq == 13:
        loop13_name = str(row.get('name_en', '')).strip()
        loop13_kanji = str(row.get('name_jp', '')).strip()

# Match Okazaki s01 to Loop s13
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if name == 'Minami' and line == 'OR Okazaki Line' and seq == 1:
        stations.at[idx, 'name_en'] = loop13_name
        stations.at[idx, 'name_jp'] = loop13_kanji
        print(f"  Okazaki s01: Minami -> {loop13_name} ({loop13_kanji})  [same hub as Loop s13]")

# 2. "Okazaki-8" (Okazaki s25) — has a number
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if 'Okazaki-8' in name:
        new_name, new_kanji = get_creative()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  Okazaki s25: {name} -> {new_name} ({new_kanji})")

# 3. "Okami-Tobu Airport (Terminal 1)" — this is fine, it's an airport terminal
# But let me simplify to just "Okami-Tobu Airport"
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Terminal 1' in name:
        stations.at[idx, 'name_en'] = 'Okami-Tobu Airport'
        stations.at[idx, 'name_jp'] = '岡見東部空港'
        print(f"  Tobu s03: {name} -> Okami-Tobu Airport (岡見東部空港)  [simplified]")

# Final verify
print("\n=== FINAL VERIFY ===")
issues = []
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    if re.search(r'\d', name) and 'Airport' not in name:
        issues.append(f"  NUMBER: {line} s{seq:02d} {name}")
    if name in ['Higashi', 'Nishi', 'Minami', 'Kita']:
        issues.append(f"  BARE DIR: {line} s{seq:02d} {name}")
    if '--' in name or name.startswith('-') or name.endswith('-'):
        issues.append(f"  HYPHEN: {line} s{seq:02d} {name}")
    parts = name.lower().split('-')
    if len(parts) >= 2:
        for i in range(len(parts)-1):
            if parts[i] == parts[i+1] and parts[i] != '':
                issues.append(f"  REPEATED: {line} s{seq:02d} {name}")

import re
if issues:
    for i in issues:
        print(i)
else:
    print("  No issues found!")

# Same-line duplicates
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
            if line == 'OR Minato Line' and n == 'Tobeguchi':
                pass
            else:
                print(f"  DUPLICATE: {line:40s}  {n}")
                dupes = True
        seen.add(n)
if not dupes:
    print("  No unexpected duplicates")

# Hub convergence check
def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

hub_groups = defaultdict(list)
for _, row in stations.iterrows():
    is_hub = bool(row.get('is_hub', False))
    if not is_hub:
        continue
    pt = row.geometry
    key = (round(pt.x, 3), round(pt.y, 3))
    hub_groups[key].append({
        'line': str(row.get('line_name', '')).strip(),
        'seq': int(row.get('sequence', 0)),
        'name': str(row.get('name_en', '')).strip(),
    })

mismatches = 0
for key, group in hub_groups.items():
    if len(group) < 2:
        continue
    names = set(g['name'] for g in group)
    if len(names) > 1:
        mismatches += 1
        print(f"  HUB MISMATCH at ({key[0]:.4f}, {key[1]:.4f}):")
        for g in group:
            print(f"    {g['line']:40s} s{g['seq']:02d}  {g['name']}")

if mismatches == 0:
    print("  All hub convergence stations share the same name!")

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
