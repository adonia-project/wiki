import geopandas as gpd
import sys, re, random
sys.stdout.reconfigure(encoding='utf-8')

# Read v5
path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Find all stations with directional prefixes
directional = ['Higashi-', 'Nishi-', 'Minami-', 'Kita-']
print("=== STATIONS WITH DIRECTIONAL PREFIXES ===\n")
dir_stations = []
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    for d in directional:
        if name.startswith(d) and not row.get('is_hub', False):
            # Skip hubs — keep their names
            dir_stations.append((idx, name, str(row.get('line_name', '')).strip(), int(row.get('sequence', 0))))
            break

for idx, name, line, seq in dir_stations:
    print(f"  {line:40s} s{seq:02d}  {name}")

print(f"\nTotal directional (non-hub): {len(dir_stations)}")

# Creative Japanese place name components
# These are realistic Japanese place name elements
CREATIVE_PREFIXES = [
    ('Aki', '秋'), ('Haru', '春'), ('Nagi', '凪'), ('Sora', '空'),
    ('Yuki', '雪'), ('Hana', '花'), ('Tsubaki', '椿'), ('Satsuki', '皐月'),
    ('Azumi', '安住'), ('Izumi', '泉'), ('Takumi', '匠'), ('Kotomi', '琴美'),
    ('Nanami', '七海'), ('Hinomi', '日見'), ('Kagami', '鏡'), ('Shinon', '紫苑'),
    ('Ami', '亜美'), ('Koharu', '小春'), ('Mizuki', '水月'), ('Naoki', '直樹'),
    ('Tatsuo', '辰男'), ('Sumire', '菫'), ('Akane', '茜'), ('Wakaba', '若葉'),
    ('Hazuki', '葉月'), ('Nagisa', '渚'), ('Tsukasa', '司'), ('Akira', '明'),
    ('Makoto', '真'), ('Kei', '圭'), ('Ryo', '涼'), ('Yui', '結'),
]

CREATIVE_SUFFIXES = [
    ('cho', '町'), ('machi', '町'), ('gawa', '川'), ('yama', '山'),
    ('hama', '浜'), ('saki', '崎'), ('hara', '原'), ('no', '野'),
    ('da', '田'), ('mura', '村'), ('sato', '里'), ('oka', '岡'),
    ('tani', '谷'), ('sawa', '沢'), ('numa', '沼'), ('ishi', '石'),
    ('ki', '木'), ('mori', '森'), ('bashi', '橋'), ('dori', '通'),
    ('ura', '浦'), ('wa', '和'), ('tsu', '津'), ('minato', '港'),
    ('seki', '関'), ('go', '郷'), ('zato', '座'), ('ba', '場'),
]

# Generate creative names
random.seed(42)  # reproducible
creative_names = {}
used = set()

for idx, name, line, seq in dir_stations:
    # Only replace ~30% of directional stations
    if random.random() > 0.3:
        continue
    
    # Generate a creative name
    attempts = 0
    while attempts < 50:
        prefix_en, prefix_jp = random.choice(CREATIVE_PREFIXES)
        suffix_en, suffix_jp = random.choice(CREATIVE_SUFFIXES)
        new_name_en = f"{prefix_en}-{suffix_en}"
        new_name_jp = f"{prefix_jp}{suffix_jp}"
        
        if new_name_en not in used:
            used.add(new_name_en)
            creative_names[idx] = (new_name_en, new_name_jp)
            break
        attempts += 1

print(f"\n=== REPLACING {len(creative_names)} DIRECTIONAL NAMES WITH CREATIVE ONES ===\n")
for idx, (en, jp) in sorted(creative_names.items(), key=lambda x: x[0]):
    row = stations.loc[idx]
    old_name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    print(f"  {line:40s} s{seq:02d}  {old_name:25s} -> {en:20s} ({jp})")
    stations.at[idx, 'name_en'] = en
    stations.at[idx, 'name_jp'] = jp

# Save
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5.gpkg'
import os
if os.path.exists(output_path):
    try:
        os.remove(output_path)
    except:
        output_path = output_path.replace('v5', 'v5b')

stations.to_file(output_path, layer='OR Stations', driver='GPKG')
print(f"\nSaved to: {output_path}")
