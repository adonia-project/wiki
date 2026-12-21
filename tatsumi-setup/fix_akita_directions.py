import geopandas as gpd
import sys, random
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Creative name pool
creative_names = [
    ('Koharu-saki', '小春崎'), ('Rin-mori', '林森'), ('Tsukasa-go', '司郷'),
    ('Sana-hama', '佐奈浜'), ('Yui-dani', '結谷'), ('Mizuki-oka', '水月岡'),
    ('Hotaru-guchi', '蛍口'), ('Sumire-ba', '菫場'), ('Aki-toge', '秋峠'),
    ('Botan-sawa', '牡丹沢'), ('Kiku-no', '菊野'), ('Nanami-guchi', '七海口'),
    ('Satsuki-hara', '皐月原'), ('Kotomi-yama', '琴美山'),
    ('Kagami-zato', '鏡座'), ('Wakaba-tani', '若葉谷'),
    ('Shinon-no', '紫苑野'), ('Hoshi-ki', '星木'), ('Sora-bashi', '空橋'),
    ('Hotaru-saki', '蛍崎'), ('Azumi-no', '安住野'),
]

random.seed(42)
used_names = set()
for _, row in stations.iterrows():
    used_names.add(str(row.get('name_en', '')).strip())

def get_creative_name():
    for _ in range(100):
        name, kanji = random.choice(creative_names)
        if name not in used_names:
            used_names.add(name)
            return name, kanji
    # Fallback
    return None, None

# ============================================================
# FIX 1: Akita station naming
# ============================================================
print("=== FIX 1: AKITA STATION ===\n")

# The hub station (Main Line s58 / Raisakura s01) currently "Akita-Minami" -> rename to "Akita"
# The old "Akita" (Main Line s63) -> rename to creative name
# The Raisakura s01 is also "Akita-Minami" at same position -> rename to "Akita"

for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    
    # Hub station: Main Line s58 "Akita-Minami" -> "Akita"
    if line == 'OR Main Line' and seq == 58 and 'Akita-Minami' in name:
        stations.at[idx, 'name_en'] = 'Akita'
        stations.at[idx, 'name_jp'] = '秋田'
        print(f"  {line} s{seq:02d}  {name} -> Akita (秋田)  [HUB — convergence with Raisakura]")
    
    # Hub station: Raisakura s01 "Akita-Minami" -> "Akita" (same station, different line)
    elif line == 'OR Raisakura Line' and seq == 1 and 'Akita' in name:
        stations.at[idx, 'name_en'] = 'Akita'
        stations.at[idx, 'name_jp'] = '秋田'
        print(f"  {line} s{seq:02d}  {name} -> Akita (秋田)  [HUB — same station as Main Line s58]")
    
    # Old "Akita" station: Main Line s63 -> creative name
    elif line == 'OR Main Line' and seq == 63 and name == 'Akita':
        new_name, new_kanji = get_creative_name()
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  {line} s{seq:02d}  Akita -> {new_name} ({new_kanji})  [was not at Shinkansen/convergence]")

# ============================================================
# FIX 2: Rename 7 wrong-direction stations
# ============================================================
print("\n=== FIX 2: WRONG DIRECTION STATIONS ===\n")

wrong_direction = [
    ('OR Main Line', 55),           # Akita-Kita
    ('OR Main Line', 48),           # Akita-Nishi
    ('OR Main Line', 37),           # Iwakuni-Kita
    ('OR Main Line', 51),           # Tokuyama-Kita
    ('OR Iyo Line', 9),             # Yamagata-Minami
    ('OR Okazaki Line', 21),       # Okazaki-Kita
    ('OR Raisakura Line', 9),       # Akita-Minami (on Raisakura, not the hub)
]

for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    if (line, seq) in wrong_direction:
        old_name = str(row.get('name_en', '')).strip()
        new_name, new_kanji = get_creative_name()
        if new_name:
            stations.at[idx, 'name_en'] = new_name
            stations.at[idx, 'name_jp'] = new_kanji
            print(f"  {line:38s} s{seq:02d}  {old_name:28s} -> {new_name:20s} ({new_kanji})")

# ============================================================
# VERIFY: All Akita stations
# ============================================================
print("\n=== AKITA STATIONS AFTER FIX ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'akita' in name.lower():
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        kanji = str(row.get('name_jp', '')).strip()
        pt = row.geometry
        d = row.get('dist_from_chuo_km', 0)
        hub = row.get('is_hub', False)
        print(f"  {line:38s} s{seq:02d}  {name:28s}  {kanji:10s}  ({pt.x:.4f}, {pt.y:.4f})  d={d:.1f}km  hub={hub}")

# ============================================================
# VERIFY: No duplicates on same line
# ============================================================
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

# Save
stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
