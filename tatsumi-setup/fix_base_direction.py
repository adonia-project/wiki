import geopandas as gpd
import sys, re, random
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Find all stations with BASE-Direction pattern (e.g., Akita-Higashi, Okazaki-Minami)
# These should be renamed to creative names (unless they're hubs)
# Keep Direction-BASE pattern (e.g., Higashi-Akita, Minami-Okazaki)

print("=== STATIONS WITH BASE-Direction PATTERN ===\n")

to_rename = []
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    is_hub = bool(row.get('is_hub', False))
    
    # Match BASE-Direction pattern
    match = re.match(r'^(.+)-(Higashi|Nishi|Minami|Kita)$', name)
    if match:
        base = match.group(1)
        direction = match.group(2)
        if is_hub:
            print(f"  {line:40s} s{seq:02d}  {name:28s}  HUB — keep")
        else:
            print(f"  {line:40s} s{seq:02d}  {name:28s}  -> rename")
            to_rename.append((idx, line, seq, name, base, direction))

print(f"\nTotal to rename: {len(to_rename)}")

# Creative name pool
creative_pool = [
    ('Hana-tsuki', '花月'), ('Aki-hara', '秋原'), ('Tsukimi-oki', '月見沖'),
    ('Koharu-guchi', '小春口'), ('Sana-ki', '佐奈木'), ('Mizuki-hara', '水月原'),
    ('Hotaru-oka', '蛍岡'), ('Sumire-tani', '菫谷'), ('Botan-bashi', '牡丹橋'),
    ('Kiku-zato', '菊座'), ('Nanami-yama', '七海山'), ('Satsuki-go', '皐月郷'),
    ('Kotomi-no', '琴美野'), ('Kagami-sawa', '鏡沢'), ('Wakaba-saki', '若葉崎'),
    ('Shinon-dani', '紫苑谷'), ('Hoshi-mori', '星森'), ('Sora-oka', '空岡'),
    ('Yui-bashi', '結橋'), ('Azumi-saki', '安住崎'), ('Riku-oka', '陸岡'),
    ('Nagi-dani', '凪谷'), ('Takumi-no', '匠野'), ('Akira-sawa', '秋沢'),
    ('Rin-mori', '林森'), ('Tsukasa-go', '司郷'), ('Sana-hama', '佐奈浜'),
    ('Yui-dani', '結谷'), ('Mizuki-oka', '水月岡'), ('Hotaru-guchi', '蛍口'),
    ('Sumire-ba', '菫場'), ('Aki-toge', '秋峠'), ('Kiku-no', '菊野'),
    ('Nanami-guchi', '七海口'), ('Satsuki-hara', '皐月原'), ('Kotomi-yama', '琴美山'),
    ('Kagami-zato', '鏡座'), ('Wakaba-tani', '若葉谷'), ('Shinon-no', '紫苑野'),
    ('Hoshi-ki', '星木'), ('Sora-bashi', '空橋'), ('Hotaru-saki', '蛍崎'),
    ('Azumi-no', '安住野'), ('Koharu-saki', '小春崎'), ('Rin-zato', '林座'),
    ('Tsukasa-oka', '司岡'), ('Hotaru-mori', '蛍森'), ('Kotomi-sawa', '琴美沢'),
    ('Aki-tani', '秋谷'), ('Tsukasa-saki', '司崎'), ('Aki-sawa', '秋沢'),
    ('Rin-bashi', '林橋'), ('Rin-dani', '林谷'), ('Yui-no', '結野'),
    ('Mizuki-ki', '水月木'), ('Mizuki-go', '水月郷'), ('Yui-numa', '結沼'),
    ('Hotaru-ba', '蛍場'), ('Tsukasa-no', '司野'), ('Aki-seki', '秋関'),
    ('Sumire-yama', '菫山'), ('Tsukimi-yama', '月見山'), ('Aki-wa', '秋和'),
    ('Aki-minato', '秋港'), ('Kotomi-ki', '琴美木'), ('Nanami-hama', '七海浜'),
    ('Aki-dori', '秋通'), ('Wakaba-zato', '若葉座'), ('Shinon-bashi', '紫苑橋'),
    ('Yui-zato', '結座'), ('Azumi-hama', '安住浜'), ('Akira-hara', '明原'),
    ('Aki-numa', '秋沼'), ('Hana-ya', '花谷'), ('Tsuki-minato', '月港'),
    ('Botan-yama', '牡丹山'), ('Hoshi-bara', '星原'), ('Riku-zato', '陸座'),
    ('Akira-yama', '明山'), ('Aki-mori', '秋森'), ('Sora-numa', '空沼'),
    ('Koharu-bashi', '小春橋'), ('Sana-no', '佐奈野'), ('Akira-oka', '明岡'),
    ('Sumire-wa', '菫和'), ('Hana-mori', '花森'), ('Akira-mori', '明森'),
    ('Botan-zato', '牡丹座'), ('Kiku-shima', '菊島'), ('Akira-toge', '明峠'),
    ('Koharu-tsu', '小春津'), ('Shinon-saki', '紫苑崎'), ('Kagami-wa', '鏡和'),
    ('Nagi-go', '凪郷'), ('Hinomi-bashi', '日見橋'), ('Shinon-minato', '紫苑港'),
    ('Akira-bashi', '明橋'), ('Azumi-ki', '安住木'), ('Takumi-go', '匠郷'),
    ('Mizuki-sawa', '水月沢'), ('Tsuki-ura', '月浦'), ('Koharu-no', '小春野'),
    ('Tsubaki-wa', '椿和'), ('Hana-hara', '花原'), ('Haru-mori', '春森'),
    ('Tsukasa-no', '司野'), ('Aki-seki', '秋関'), ('Kagami-seki', '鏡関'),
    ('Hana-ba', '花場'), ('Tsubaki-tani', '椿谷'), ('Wakaba-saki', '若葉崎'),
    ('Koharu-tsu', '小春津'), ('Shinon-saki', '紫苑崎'), ('Kagami-wa', '鏡和'),
    ('Nagi-go', '凪郷'), ('Hinomi-bashi', '日見橋'), ('Shinon-minato', '紫苑港'),
    ('Akira-bashi', '明橋'), ('Azumi-ki', '安住木'), ('Takumi-go', '匠郷'),
    ('Mizuki-sawa', '水月沢'), ('Tsuki-ura', '月浦'),
]

random.seed(2024)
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

# Apply renames
print("\n=== RENAMING ===\n")
for idx, line, seq, old_name, base, direction in to_rename:
    new_name, new_kanji = get_creative()
    if new_name:
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  {line:40s} s{seq:02d}  {old_name:28s} -> {new_name:20s} ({new_kanji})")
    else:
        print(f"  {line:40s} s{seq:02d}  {old_name:28s} -> NO NAME AVAILABLE")

# Verify no remaining BASE-Direction patterns (non-hub)
print("\n=== REMAINING BASE-Direction STATIONS (should only be hubs) ===\n")
remaining = []
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    is_hub = bool(row.get('is_hub', False))
    match = re.match(r'^(.+)-(Higashi|Nishi|Minami|Kita)$', name)
    if match:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:40s} s{seq:02d}  {name:28s}  hub={is_hub}")
        remaining.append((line, seq, name, is_hub))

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
