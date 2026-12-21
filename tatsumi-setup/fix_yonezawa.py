import geopandas as gpd
import sys, random
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Creative name pool — different from previous batch
creative_pool = [
    ('Hana-tsuki', '花月'), ('Aki-hara', '秋原'), ('Tsukimi-oki', '月見沖'),
    ('Koharu-guchi', '小春口'), ('Rin-zato', '林座'), ('Sana-ki', '佐奈木'),
    ('Mizuki-hara', '水月原'), ('Hotaru-oka', '蛍岡'), ('Sumire-tani', '菫谷'),
    ('Botan-bashi', '牡丹橋'), ('Kiku-zato', '菊座'), ('Nanami-yama', '七海山'),
    ('Satsuki-go', '皐月郷'), ('Kotomi-no', '琴美野'),
    ('Kagami-sawa', '鏡沢'), ('Wakaba-saki', '若葉崎'),
    ('Shinon-dani', '紫苑谷'), ('Hoshi-mori', '星森'), ('Sora-oka', '空岡'),
    ('Yui-bashi', '結橋'), ('Azumi-saki', '安住崎'),
    ('Riku-oka', '陸岡'), ('Nagi-dani', '凪谷'),
    ('Takumi-no', '匠野'), ('Akira-sawa', '秋沢'),
]

random.seed(99)
used = set()
for _, row in stations.iterrows():
    used.add(str(row.get('name_en', '')).strip())

def get_creative():
    for _ in range(200):
        name, kanji = random.choice(creative_pool)
        if name not in used:
            used.add(name)
            return name, kanji
    return None, None

# ============================================================
# YONEZAWA FIX
# ============================================================
# Current state:
#   Main Line s30 "Kiku-shima" (157.9233, -16.8485) — HUB, convergence with Connector
#   Connector s01 "Yonezawa" (157.9233, -16.8485) — same station as Main Line s30
#   Main Line s33 "Yonezawa" (157.8928, -16.8032) — NOT at convergence
#   Main Line s31 "Minami-Yonezawa" (157.9131, -16.8283)
#   Main Line s29 "Yonezawa-Minami" (157.9453, -16.8775)
#   Fukushima Line s15 "Yonezawa" (157.8945, -16.9036) — HUB, convergence with Connector (other end)
#   Fukushima Line s14 "Minami-Yonezawa" (157.9346, -16.8912)
#   Connector s02 "Minami-Yonezawa" (157.9121, -16.8787)
#   Connector s03 "Riku-zato" (157.8945, -16.9036) — same position as Fukushima Line s15
#
# Fix:
#   1. Main Line s30 "Kiku-shima" -> "Yonezawa" (the real Yonezawa, at convergence)
#   2. Connector s01 "Yonezawa" -> keep (already correct, same station)
#   3. Main Line s33 "Yonezawa" -> creative (not at convergence)
#   4. Main Line s31 "Minami-Yonezawa" -> creative
#   5. Main Line s29 "Yonezawa-Minami" -> creative
#   6. Fukushima Line s15 "Yonezawa" -> creative (Fukushima end of connector, not main Yonezawa)
#   7. Connector s03 "Riku-zato" -> match Fukushima Line s15's new name (same hub)
#   8. Fukushima Line s14 "Minami-Yonezawa" -> creative
#   9. Connector s02 "Minami-Yonezawa" -> creative

print("=== YONEZAWA FIX ===\n")

# Assign creative names first
renames = {}
# Main Line s33 (old Yonezawa, not at convergence)
renames[('OR Main Line', 33)] = get_creative()
# Main Line s31 Minami-Yonezawa
renames[('OR Main Line', 31)] = get_creative()
# Main Line s29 Yonezawa-Minami
renames[('OR Main Line', 29)] = get_creative()
# Fukushima Line s15 (old Yonezawa, Fukushima end) and Connector s03 (same station)
fuku_name, fuku_kanji = get_creative()
renames[('OR Fukushima Line', 15)] = (fuku_name, fuku_kanji)
renames[('OR Yonezawa - Fukushima Connector', 3)] = (fuku_name, fuku_kanji)  # match!
# Fukushima Line s14 Minami-Yonezawa
renames[('OR Fukushima Line', 14)] = get_creative()
# Connector s02 Minami-Yonezawa
renames[('OR Yonezawa - Fukushima Connector', 2)] = get_creative()

# Apply renames
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    key = (line, seq)
    old_name = str(row.get('name_en', '')).strip()
    
    if key in renames:
        new_name, new_kanji = renames[key]
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  {line:40s} s{seq:02d}  {old_name:28s} -> {new_name:20s} ({new_kanji})")
    elif line == 'OR Main Line' and seq == 30 and 'Kiku' in old_name:
        stations.at[idx, 'name_en'] = 'Yonezawa'
        stations.at[idx, 'name_jp'] = '米沢'
        print(f"  {line:40s} s{seq:02d}  {old_name:28s} -> Yonezawa              (米沢)  [HUB — convergence]")

# Verify
print("\n=== YONEZAWA STATIONS AFTER FIX ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'yonezawa' in name.lower() or 'kiku' in name.lower():
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        kanji = str(row.get('name_jp', '')).strip()
        pt = row.geometry
        d = row.get('dist_from_chuo_km', 0)
        hub = row.get('is_hub', False)
        print(f"  {line:40s} s{seq:02d}  {name:28s}  {kanji:16s}  ({pt.x:.4f}, {pt.y:.4f})  d={d:.1f}km  hub={hub}")

# Duplicate check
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

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
