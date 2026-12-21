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
    ('Tsubaki-ura', '椿浦'), ('Tsubaki-no', '椿野'),
    ('Tsubaki-sawa', '椿沢'), ('Tsubaki-hama', '椿浜'),
    ('Tsubaki-ki', '椿木'), ('Tsubaki-dori', '椿通'),
    ('Tsubaki-guchi', '椿口'), ('Tsubaki-zato', '椿座'),
]

random.seed(888)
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

print("=== FIXES ===\n")

# ============================================================
# 1. TOKUYAMA: Rename hub (s49) to "Tokuyama", rename old s47 to creative
# ============================================================
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    
    # s49 Minami-Tokuyama -> Tokuyama (it's at the Shinkansen)
    if line == 'OR Main Line' and seq == 49:
        stations.at[idx, 'name_en'] = 'Tokuyama'
        stations.at[idx, 'name_jp'] = '徳山'
        print(f"  Main s49: {name} -> Tokuyama (徳山)  [at Shinkansen, 0.2km]")
    
    # s47 Tokuyama -> creative (not at Shinkansen, 4km away)
    elif line == 'OR Main Line' and seq == 47:
        new_name, new_kanji = get_creative()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  Main s47: {name} -> {new_name} ({new_kanji})  [was 4km from Shinkansen]")

# ============================================================
# 2. YAMAGATA: 
#    - Nishi-Yamagata (Yamagata s07 / Iyo s10) -> Hon-Yamagata
#    - Loop s11 "Yamagata" -> creative (not the real Yamagata)
#    - Kita-Yamagata (Yamagata s06) -> creative (south of Hon-Yamagata, not north)
# ============================================================
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    
    # Nishi-Yamagata -> Hon-Yamagata (both lines)
    if name == 'Nishi-Yamagata':
        stations.at[idx, 'name_en'] = 'Hon-Yamagata'
        stations.at[idx, 'name_jp'] = '本山形'
        print(f"  {line} s{seq:02d}: Nishi-Yamagata -> Hon-Yamagata (本山形)  [convergence hub]")
    
    # Loop s11 Yamagata -> creative
    elif line == 'OR Okami Loop Line' and seq == 11 and name == 'Yamagata':
        new_name, new_kanji = get_creative()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  Loop s11: Yamagata -> {new_name} ({new_kanji})  [not the real Yamagata station]")
    
    # Kita-Yamagata -> creative (south of Hon-Yamagata, not north)
    elif name == 'Kita-Yamagata':
        new_name, new_kanji = get_creative()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  {line} s{seq:02d}: Kita-Yamagata -> {new_name} ({new_kanji})  [south of Hon-Yamagata, not north]")

# ============================================================
# 3. HAZU/SHITARA: Rename directionals with wrong dominant axis
#    - Minami-Hazu (Hazu s02): more east than south -> creative
#    - Higashi-Hazu (Nishi-Harujima s26): more south than east -> creative
#    - Minami-Shitara (Hazu s06): more east than south -> creative
#    - Minami-Mizuhama (Hazu s08): more east than south -> creative
# ============================================================
hazu_shitara_renames = [
    ('OR Hazu Line', 2),        # Minami-Hazu
    ('OR Nishi-Harujima Main Line', 26),  # Higashi-Hazu
    ('OR Hazu Line', 6),        # Minami-Shitara
    ('OR Hazu Line', 8),        # Minami-Mizuhama
]

for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    key = (line, seq)
    
    if key in hazu_shitara_renames:
        old_name = str(row.get('name_en', '')).strip()
        new_name, new_kanji = get_creative()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  {line:40s} s{seq:02d}: {old_name} -> {new_name} ({new_kanji})  [wrong directional]")

# Verify
print("\n=== VERIFY ===")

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
                pass  # expected
            else:
                print(f"  DUPLICATE: {line:40s}  {n}")
                dupes = True
        seen.add(n)
if not dupes:
    print("  No unexpected duplicates on any line")

# Hub convergence mismatch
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

# Show Tokuyama and Yamagata after fix
print("\n=== TOKUYAMA AFTER FIX ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'tokuyama' in name.lower():
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        print(f"  {line:40s} s{seq:02d}  {name:28s}  ({pt.x:.4f}, {pt.y:.4f})")

print("\n=== YAMAGATA AFTER FIX ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'yamagata' in name.lower():
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        is_hub = bool(row.get('is_hub', False))
        print(f"  {line:40s} s{seq:02d}  {name:28s}  hub={is_hub}  ({pt.x:.4f}, {pt.y:.4f})")

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
