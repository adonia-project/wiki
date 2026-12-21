import geopandas as gpd
import sys, random
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Show current state of the stations to swap/rename
print("=== CURRENT STATE ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if (line == 'OR Okami Loop Line' and seq == 14) or \
       (line == 'OR Iyo Line' and seq in [5, 6]) or \
       'Karasaki' in name or 'Yui-numa' in name:
        pt = row.geometry
        kanji = str(row.get('name_jp', '')).strip()
        print(f"  {line:40s} s{seq:02d}  {name:20s}  {kanji:16s}  ({pt.x:.4f}, {pt.y:.4f})")

# Fix 1: Rename Loop s14 to creative name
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
    ('Tsubaki-oka', '椿岡'), ('Tsubaki-hara', '椿原'), ('Tsubaki-zato', '椿座'),
    ('Tsubaki-dani', '椿谷'), ('Tsubaki-bashi', '椿橋'), ('Tsubaki-saki', '椿崎'),
    ('Tsubaki-minato', '椿港'), ('Tsubaki-mori', '椿森'), ('Tsubaki-sawa', '椿沢'),
    ('Tsubaki-yama', '椿山'), ('Tsubaki-no', '椿野'), ('Tsubaki-hama', '椿浜'),
    ('Tsubaki-ki', '椿木'), ('Tsubaki-tani', '椿谷'), ('Tsubaki-ura', '椿浦'),
]

random.seed(314)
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

print("\n=== FIXES ===\n")

# Fix 1: Rename Loop s14 "Minami-Okami" -> creative
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if line == 'OR Okami Loop Line' and seq == 14:
        new_name, new_kanji = get_creative()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  Loop s14: Minami-Okami -> {new_name} ({new_kanji})")

# Fix 2: Swap Karasaki and Yui-numa on Iyo Line
# Iyo Line s05 was "Yui-numa" (was Kita-Karasaki, renamed to Yui-numa)
# Iyo Line s06 was "Karasaki" (the original Karasaki station)
# Carl says Yui-numa was closer to the subway Karasaki station, so swap them
# s05 -> Karasaki, s06 -> Yui-numa
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    if line == 'OR Iyo Line' and seq == 5:
        # Currently Yui-numa -> swap to Karasaki
        old_kanji = str(row.get('name_jp', '')).strip()
        stations.at[idx, 'name_en'] = 'Karasaki'
        stations.at[idx, 'name_jp'] = '唐崎'
        print(f"  Iyo s05: {name} ({old_kanji}) -> Karasaki (唐崎)")
    
    elif line == 'OR Iyo Line' and seq == 6:
        # Currently Karasaki -> swap to Yui-numa
        old_kanji = str(row.get('name_jp', '')).strip()
        stations.at[idx, 'name_en'] = 'Yui-numa'
        stations.at[idx, 'name_jp'] = '結沼'
        print(f"  Iyo s06: {name} ({old_kanji}) -> Yui-numa (結沼)")

# Verify
print("\n=== AFTER FIX ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if (line == 'OR Okami Loop Line' and seq == 14) or \
       (line == 'OR Iyo Line' and seq in [5, 6]):
        pt = row.geometry
        kanji = str(row.get('name_jp', '')).strip()
        print(f"  {line:40s} s{seq:02d}  {name:20s}  {kanji:16s}  ({pt.x:.4f}, {pt.y:.4f})")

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
