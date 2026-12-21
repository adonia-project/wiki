import geopandas as gpd
import sys, random
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Creative pool for stations that need new names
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

random.seed(555)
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

print("=== FIXING HUB NAME MISMATCHES ===\n")

fixes = [
    # (line, seq, new_name_en, new_name_jp)
    
    # 1. Group 17: Iwashi s16 "Kita-Iyo" + Iyo s16 "Iyo" -> both "Iyo"
    #    Iyo is the main town name. The convergence hub should be "Iyo".
    ('OR Iwashi Line', 16, 'Iyo', '伊予'),
    ('OR Iyo Line', 16, 'Iyo', '伊予'),
    
    # 2. Group 21: Minato s05 "Tobeguchi" + Main s09 "Tobeguchi" + Minato s07 "Tsuki-minato"
    #    s07 is at the same position — should be "Tobeguchi" too
    ('OR Minato Line', 7, 'Tobeguchi', '砥部口'),
    
    # 3. Group 32: Main s19 "Koharu-bashi" + Ishite s07 "Satsuki-bashi" -> pick one
    #    These are at the same position (Main/Ishite convergence). Use a creative name.
    #    Actually, this is near Takanoko area. Let me use a creative name.
    ('OR Main Line', 19, 'Koharu-bashi', '小春橋'),
    ('OR Ishite Line', 7, 'Koharu-bashi', '小春橋'),
    
    # 4. Group 44: Main s24 "Higashi-Kurose" + Kurose s01 "Minami-Kurose" -> pick one
    #    This is the convergence of Main Line and Kurose Line. Use "Kurose" (the town name).
    ('OR Main Line', 24, 'Kurose', '黒瀬'),
    ('OR Kurose Line', 1, 'Kurose', '黒瀬'),
    
    # 5. Group 53: Okazaki s27 "Okazaki-9" + Nishi-Harujima s21 "Minami-Okazaki" -> pick one
    #    This is the convergence of Okazaki Line and Nishi-Harujima Line. Use "Okazaki".
    ('OR Okazaki Line', 27, 'Okazaki', '岡崎'),
    ('OR Nishi-Harujima Main Line', 21, 'Okazaki', '岡崎'),
    
    # 6. Group 54: Fukushima s22 "Hana-ya" + Nishi-Harujima s20 "Fukushima" -> pick one
    #    This is the convergence of Fukushima Line and Nishi-Harujima Line. Use "Fukushima".
    ('OR Fukushima Line', 22, 'Fukushima', '福島'),
    ('OR Nishi-Harujima Main Line', 20, 'Fukushima', '福島'),
    
    # 7. Group 58: Fukushima s05 "Hoshi-bara" + Ishite s02 "Sumire-hara" -> pick one
    #    This is the convergence of Fukushima Line and Ishite Line. Use a creative name.
    ('OR Fukushima Line', 5, 'Hoshi-bara', '星原'),
    ('OR Ishite Line', 2, 'Hoshi-bara', '星原'),
]

# Apply fixes
for line, seq, new_name, new_kanji in fixes:
    for idx, row in stations.iterrows():
        rline = str(row.get('line_name', '')).strip()
        rseq = int(row.get('sequence', 0))
        if rline == line and rseq == seq:
            old_name = str(row.get('name_en', '')).strip()
            old_kanji = str(row.get('name_jp', '')).strip()
            stations.at[idx, 'name_en'] = new_name
            stations.at[idx, 'name_jp'] = new_kanji
            if old_name != new_name:
                print(f"  {line:40s} s{seq:02d}  {old_name:28s} -> {new_name:20s} ({new_kanji})")
            else:
                print(f"  {line:40s} s{seq:02d}  {old_name:28s} -> {new_name:20s} ({new_kanji})  [kanji updated]")

# Now check: did we create new duplicates by renaming stations to town names?
# "Kurose" — was there already a "Kurose" on the Main Line? We renamed Main s21 to "Sora-hara" earlier.
# "Okazaki" — was there already "Okazaki" on the Okazaki Line? Yes, s19 "Okazaki". 
# "Fukushima" — was there already "Fukushima"? We renamed Fukushima s23 to "Hana-saki" earlier.
# Let me check

print("\n=== CHECKING FOR NEW DUPLICATES ===\n")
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

# Check cross-line duplicates at different positions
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

print("\n=== CROSS-LINE DUPLICATES AT DIFFERENT POSITIONS ===\n")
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

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
