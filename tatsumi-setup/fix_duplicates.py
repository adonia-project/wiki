import geopandas as gpd
import sys, random
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Creative name pool — fresh batch
creative_pool = [
    ('Tsukimi-ura', '月見浦'), ('Koharu-mori', '小春森'), ('Rin-toge', '林峠'),
    ('Sana-tani', '佐奈谷'), ('Yui-saki', '結崎'), ('Mizuki-go', '水月郷'),
    ('Hotaru-hara', '蛍原'), ('Sumire-oka', '菫岡'), ('Botan-no', '牡丹野'),
    ('Kiku-hama', '菊浜'), ('Nanami-tani', '七海谷'), ('Satsuki-ba', '皐月場'),
    ('Kotomi-zato', '琴美座'), ('Kagami-bashi', '鏡橋'), ('Wakaba-ki', '若葉木'),
    ('Shinon-oka', '紫苑岡'), ('Hoshi-tani', '星谷'), ('Sora-dani', '空谷'),
    ('Yui-mori', '結森'), ('Azumi-bashi', '安住橋'), ('Riku-sawa', '陸沢'),
    ('Nagi-hama', '凪浜'), ('Takumi-ba', '匠場'), ('Akira-zato', '明座'),
    ('Hana-dani', '花谷'), ('Aki-saki', '秋崎'), ('Tsukasa-hara', '司原'),
    ('Koharu-tani', '小春谷'), ('Rin-oka', '林岡'), ('Sana-bashi', '佐奈橋'),
    ('Mizuki-no', '水月野'), ('Hotaru-zato', '蛍座'), ('Sumire-saki', '菫崎'),
    ('Botan-ki', '牡丹木'), ('Kiku-hara', '菊原'), ('Nanami-no', '七海野'),
    ('Satsuki-ki', '皐月木'), ('Kotomi-ba', '琴美場'), ('Kagami-tani', '鏡谷'),
    ('Wakaba-hara', '若葉原'), ('Shinon-mori', '紫苑森'), ('Hoshi-bashi', '星橋'),
    ('Sora-zato', '空座'), ('Yui-tani', '結谷'), ('Azumi-tani', '安住谷'),
    ('Riku-hara', '陸原'), ('Nagi-oka', '凪岡'), ('Takumi-saki', '匠崎'),
    ('Akira-hama', '明浜'), ('Hana-saki', '花崎'), ('Aki-mori', '秋森'),
    ('Tsukasa-bashi', '司橋'), ('Koharu-hama', '小春浜'), ('Rin-hara', '林原'),
    ('Sana-mori', '佐奈森'), ('Yui-sawa', '結沢'), ('Mizuki-tani', '水月谷'),
    ('Hotaru-no', '蛍野'), ('Sumire-zato', '菫座'), ('Botan-tani', '牡丹谷'),
    ('Kiku-dani', '菊谷'), ('Nanami-bashi', '七海橋'), ('Satsuki-yama', '皐月山'),
    ('Kotomi-dani', '琴美谷'), ('Kagami-no', '鏡野'), ('Wakaba-mori', '若葉森'),
    ('Shinon-hara', '紫苑原'), ('Hoshi-sawa', '星沢'), ('Sora-hara', '空原'),
    ('Yui-oka', '結岡'), ('Azumi-oka', '安住岡'), ('Riku-bashi', '陸橋'),
    ('Nagi-saki', '凪崎'), ('Takumi-tani', '匠谷'), ('Akira-ki', '明木'),
    ('Hana-mori', '花森'), ('Aki-bashi', '秋橋'), ('Tsukasa-yama', '司山'),
    ('Koharu-sawa', '小春沢'), ('Rin-tani', '林谷'), ('Sana-hara', '佐奈原'),
    ('Yui-hama', '結浜'), ('Mizuki-zato', '水月座'), ('Hotaru-hama', '蛍浜'),
    ('Sumire-no', '菫野'), ('Botan-oka', '牡丹岡'), ('Kiku-bashi', '菊橋'),
    ('Nanami-oka', '七海岡'), ('Satsuki-bashi', '皐月橋'), ('Kotomi-hara', '琴美原'),
    ('Kagami-hama', '鏡浜'), ('Wakaba-bashi', '若葉橋'), ('Shinon-tani', '紫苑谷'),
    ('Hoshi-zato', '星座'), ('Sora-mori', '空森'), ('Yui-tsu', '結津'),
    ('Azumi-hara', '安住原'), ('Riku-no', '陸野'), ('Nagi-bashi', '凪橋'),
    ('Takumi-hara', '匠原'), ('Akira-tani', '明谷'), ('Hana-yama', '花山'),
    ('Aki-oka', '秋岡'), ('Tsukasa-hama', '司浜'), ('Koharu-oka', '小春岡'),
]

random.seed(777)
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

# ============================================================
# RENAME PLAN
# ============================================================
# Each entry: (line_name, sequence) -> rename
# The station that KEEPS the name is not listed

renames = {
    # 1. Fukushima — keep Nishi-Harujima s20 (hub), rename Fukushima Line s23
    ('OR Fukushima Line', 23): True,
    
    # 2. Higashi-Hazu — keep Nishi-Harujima s26 (closer to Hazu hub), rename Hazu Line s03
    ('OR Hazu Line', 3): True,
    
    # 3. Iyo — keep Iyo Line s16 (hub, convergence), rename Iwashi Line s15
    ('OR Iwashi Line', 15): True,
    
    # 4. Kamiya-cho — keep Loop s05 + Iwashi s01 (same pos), rename Main Line s02
    ('OR Main Line', 2): True,
    
    # 5. Kurose — keep Kurose Line s02 (it's the Kurose Line's station), rename Main Line s21
    ('OR Main Line', 21): True,
    
    # 6. Minami-Kurose — keep Kurose Line s01 (hub), rename Main Line s23
    ('OR Main Line', 23): True,
    
    # 7. Minami-Okazaki — keep Nishi-Harujima s21 (hub), rename Okazaki Line s22
    ('OR Okazaki Line', 22): True,
    
    # 8. Mitsu-Minato — keep Yamagata Line s02 (hub), rename Iwashi Line s05
    ('OR Iwashi Line', 5): True,
    
    # 9. Nishio — keep Okazaki Line s08, rename Ishite Line s12
    ('OR Ishite Line', 12): True,
    
    # 10. Okami — keep Loop s14, rename the other 3
    ('OR Main Line', 15): True,
    ('OR Okazaki Line', 2): True,
    ('OR Fukushima Line', 2): True,
    
    # 11. Okazaki — keep Okazaki Line s19, rename Nishi-Harujima s19
    ('OR Nishi-Harujima Main Line', 19): True,
    
    # 12. Samegawa — keep Fukushima Line s21, rename Nishi-Harujima s15
    ('OR Nishi-Harujima Main Line', 15): True,
    
    # 13. Shigenobu — keep Fukushima Line s08, rename Ishite Line s04
    ('OR Ishite Line', 4): True,
    
    # 14. Takahata — keep Main Line s27, rename Fukushima Line s13
    ('OR Fukushima Line', 13): True,
    
    # 15. Takanoko — keep Fukushima Line s11 (hub), rename Main Line s22 and Ishite Line s07
    ('OR Main Line', 22): True,
    ('OR Ishite Line', 7): True,
    
    # 16. Yamagata — keep Loop s11 (hub), rename Yamagata Line s05 and Iyo Line s12
    ('OR Yamagata Line', 5): True,
    ('OR Iyo Line', 12): True,
}

print("=== RENAMING DUPLICATE STATIONS ===\n")

renamed_count = 0
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    key = (line, seq)
    
    if key in renames:
        old_name = str(row.get('name_en', '')).strip()
        new_name, new_kanji = get_creative()
        if new_name:
            stations.at[idx, 'name_en'] = new_name
            stations.at[idx, 'name_jp'] = new_kanji
            print(f"  {line:40s} s{seq:02d}  {old_name:28s} -> {new_name:20s} ({new_kanji})")
            renamed_count += 1

print(f"\n  Total renamed: {renamed_count}")

# Verify: no more cross-line duplicates at different positions
from collections import defaultdict
from shapely.geometry import Point

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

name_to_stations = defaultdict(list)
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    name_to_stations[name].append((line, row.geometry, row.get('is_hub', False)))

print("\n=== REMAINING CROSS-LINE DUPLICATES ===\n")
remaining_problems = 0
for name in sorted(name_to_stations.keys()):
    entries = name_to_stations[name]
    if len(entries) < 2:
        continue
    lines = set(e[0] for e in entries)
    if len(lines) < 2:
        continue
    # Check positions
    all_same = True
    for i in range(len(entries)):
        for j in range(i+1, len(entries)):
            d = dist_km(entries[i][1], entries[j][1])
            if d > 0.5:
                all_same = False
    if all_same:
        print(f"  {name:28s} — SAME POS (OK)")
    else:
        remaining_problems += 1
        for line, pt, hub in entries:
            print(f"  {name:28s}  {line:40s}  ({pt.x:.4f}, {pt.y:.4f})  hub={hub}  *** DIFFERENT ***")

if remaining_problems == 0:
    print("\n  All cross-line duplicates are at the same position (convergence OK)")

# Duplicate check (same line)
print("\n=== SAME-LINE DUPLICATE CHECK ===")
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

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
