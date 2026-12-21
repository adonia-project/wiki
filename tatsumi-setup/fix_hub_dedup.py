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
    ('Yui-mori', '結森'), ('Azumi-bashi', '安住橋'), ('Riku-sawa', '陸沢'),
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
]

random.seed(111)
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

print("=== FIXING SAME-LINE DUPLICATES ===\n")

# 1. Minato Line s07: now "Tobeguchi" but s05 is also "Tobeguchi" — rename s07
#    Actually, s05 and s07 are at the same position on the Minato Line.
#    s05 is the convergence hub with Main Line. s07 is at the same position.
#    This means s07 is probably a duplicate of s05 on the same line.
#    Rename s07 to a creative name.
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    if line == 'OR Minato Line' and seq == 7:
        new_name, new_kanji = get_creative()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  Minato s07: {name} -> {new_name} ({new_kanji})")

# 2. Okazaki Line s19: "Okazaki" — but s27 is now also "Okazaki" (convergence hub)
#    s27 is the hub (convergence with Nishi-Harujima). s19 is a regular station.
#    Rename s19 to creative name.
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    if line == 'OR Okazaki Line' and seq == 19:
        new_name, new_kanji = get_creative()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  Okazaki s19: {name} -> {new_name} ({new_kanji})")

# 3. Kurose Line s02: "Kurose" — but s01 is now also "Kurose" (convergence hub)
#    s01 is the hub (convergence with Main Line). s02 is a regular station.
#    Rename s02 to creative name.
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    if line == 'OR Kurose Line' and seq == 2:
        new_name, new_kanji = get_creative()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  Kurose s02: {name} -> {new_name} ({new_kanji})")

# Verify: no same-line duplicates
print("\n=== DUPLICATE CHECK ===")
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
            print(f"  DUPLICATE: {line:40s}  {n}")
            dupes = True
        seen.add(n)
if not dupes:
    print("  No duplicates on any line")

# Cross-line check
from shapely.geometry import Point
def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

name_to_stations = defaultdict(list)
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    name_to_stations[name].append((line, row.geometry))

print("\n=== CROSS-LINE DUPLICATES AT DIFFERENT POSITIONS ===")
cross_problems = 0
for name in sorted(name_to_stations.keys()):
    entries = name_to_stations[name]
    if len(entries) < 2:
        continue
    lines = set(e[0] for e in entries)
    if len(lines) < 2:
        continue
    all_same = True
    for i in range(len(entries)):
        for j in range(i+1, len(entries)):
            d = dist_km(entries[i][1], entries[j][1])
            if d > 0.5:
                all_same = False
    if not all_same:
        cross_problems += 1
        for line, pt in entries:
            print(f"  {name:28s}  {line:40s}  ({pt.x:.4f}, {pt.y:.4f})  *** DIFFERENT ***")

if cross_problems == 0:
    print("  All cross-line duplicates are at same position (OK)")

# Re-audit hub convergence mismatches
print("\n=== HUB CONVERGENCE MISMATCH CHECK ===")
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
        'pt': pt,
    })

mismatches = 0
for key, group in hub_groups.items():
    if len(group) < 2:
        continue
    names = set(g['name'] for g in group)
    if len(names) > 1:
        mismatches += 1
        print(f"\n  *** MISMATCH at ({key[0]:.4f}, {key[1]:.4f}):")
        for g in group:
            print(f"    {g['line']:40s} s{g['seq']:02d}  {g['name']}")

if mismatches == 0:
    print("  All hub convergence stations share the same name!")

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
