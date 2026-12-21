import geopandas as gpd
import sys, re, random
sys.stdout.reconfigure(encoding='utf-8')

# Read v5b
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(stations_path, layer='OR Stations')

# The 32 wrong-direction stations to rename
# Format: (line_name, sequence, old_name) -> (new_name_en, new_name_jp)
wrong_stations = [
    ('OR Okami Loop Line', 7, 'Minami-Okami'),
    ('OR Iwashi Line', 17, 'Higashi-Iyo'),
    ('OR Main Line', 69, 'Kita-Odate'),
    ('OR Main Line', 67, 'Nishi-Odate'),
    ('OR Main Line', 61, 'Kita-Akita'),
    ('OR Main Line', 59, 'Nishi-Akita'),
    ('OR Main Line', 39, 'Kita-Noshiro'),
    ('OR Main Line', 36, 'Kita-Yokote'),
    ('OR Main Line', 30, 'Nishi-Yonezawa'),
    ('OR Main Line', 25, 'Minami-Takahata'),
    ('OR Main Line', 20, 'Minami-Takanoko'),
    ('OR Main Line', 19, 'Nishi-Takanoko'),
    ('OR Main Line', 56, 'Minami-Kaminoseki'),
    ('OR Iyo Line', 14, 'Higashi-Iyo'),
    ('OR Iyo Line', 5, 'Kita-Karasaki'),
    ('OR Iyo Line', 2, 'Kita-Sugisawa'),
    ('OR Okazaki Line', 9, 'Higashi-Shinshiro'),
    ('OR Minato Line', 7, 'Minami-Tobeguchi'),
    ('OR Fukushima Line', 22, 'Minami-Fukushima'),
    ('OR Fukushima Line', 19, 'Minami-Kawanishi'),
    ('OR Fukushima Line', 9, 'Nishi-Takanoko'),
    ('OR Fukushima Line', 6, 'Minami-Shigenobu'),
    ('OR Fukushima Line', 5, 'Nishi-Shigenobu'),
    ('OR Yonezawa - Fukushima Connector', 3, 'Nishi-Yonezawa'),
    ('OR Ishite Line', 14, 'Minami-Shinshiro'),
    ('OR Ishite Line', 13, 'Higashi-Shinshiro'),
    ('OR Ishite Line', 9, 'Minami-Ishite'),
    ('OR Ishite Line', 2, 'Minami-Shigenobu'),
    ('OR Kurose Line', 3, 'Minami-Komatsu'),
    ('OR Raisakura Line', 8, 'Nishi-Akita'),
    ('OR Raisakura Line', 3, 'Nishi-Mitane'),
    ('OR Nishi-Harujima Main Line', 10, 'Nishi-Iwase'),
]

# Creative Japanese name components
# Format: (romaji, kanji)
NAME_FIRST = [
    ('Koharu', '小春'), ('Tsubaki', '椿'), ('Hana', '花'), ('Haru', '春'),
    ('Tsukasa', '司'), ('Aki', '秋'), ('Sumire', '菫'), ('Kagami', '鏡'),
    ('Wakaba', '若葉'), ('Shinon', '紫苑'), ('Nagi', '凪'), ('Kotomi', '琴美'),
    ('Nanami', '七海'), ('Yui', '結'), ('Akira', '明'), ('Azumi', '安住'),
    ('Takumi', '匠'), ('Mizuki', '水月'), ('Hinomi', '日見'), ('Sakura', '桜'),
    ('Ayame', '菖蒲'), ('Kaede', '楓'), ('Satsuki', '皐月'), ('Rin', '林'),
    ('Hotaru', '蛍'), ('Yuki', '雪'), ('Kaze', '風'), ('Sora', '空'),
    ('Asuka', '飛鳥'), ('Rei', '麗'), ('Mio', '澪'), ('Izumi', '泉'),
    ('Natsuki', '夏樹'), ('Fuyu', '冬'), ('Kiku', '菊'), ('Botan', '牡丹'),
    ('Riku', '陸'), ('Sana', '佐奈'), ('Tsuki', '月'), ('Hoshi', '星'),
]

NAME_SECOND = [
    ('hara', '原'), ('mori', '森'), ('saki', '崎'), ('tani', '谷'),
    ('seki', '関'), ('wa', '和'), ('ba', '場'), ('tsu', '津'),
    ('oka', '岡'), ('go', '郷'), ('bashi', '橋'), ('hama', '浜'),
    ('zato', '座'), ('dori', '通'), ('sawa', '沢'), ('ki', '木'),
    ('minato', '港'), ('no', '野'), ('yama', '山'), ('kawa', '川'),
    ('ishi', '石'), ('numa', '沼'), ('dani', '谷'), ('bara', '原'),
    ('hara', '原'), ('kawa', '川'), ('shima', '島'), ('ura', '浦'),
    ('toge', '峠'), ('ya', '谷'), ('date', '館'), ('saka', '坂'),
]

random.seed(42)  # reproducible

# Generate unique names
used_names = set()
# Collect all existing names to avoid collisions
for _, row in stations.iterrows():
    used_names.add(str(row.get('name_en', '')).strip())

replacements = []
for line_name, seq, old_name in wrong_stations:
    # Generate a name
    while True:
        first = random.choice(NAME_FIRST)
        second = random.choice(NAME_SECOND)
        new_name = f"{first[0]}-{second[0]}"
        new_kanji = f"{first[1]}{second[1]}"
        
        if new_name not in used_names and new_kanji not in used_names:
            used_names.add(new_name)
            used_names.add(new_kanji)
            break
    
    replacements.append((line_name, seq, old_name, new_name, new_kanji))

# Apply replacements
print("=== RENAMING WRONG-DIRECTION STATIONS ===\n")
for line_name, seq, old_name, new_name, new_kanji in replacements:
    # Find the station
    mask = (stations['line_name'] == line_name) & (stations['sequence'] == seq)
    if mask.any():
        idx = stations[mask].index[0]
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_kanji
        print(f"  {line_name:40s} s{seq:02d}  {old_name:30s} -> {new_name:20s} ({new_kanji})")
    else:
        print(f"  NOT FOUND: {line_name} s{seq:02d} {old_name}")

# Save
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
import os
if os.path.exists(output_path):
    try:
        os.remove(output_path)
    except:
        output_path = output_path.replace('v5b', 'v5c')

stations.to_file(output_path, layer='OR Stations', driver='GPKG')
print(f"\nSaved to: {output_path}")
print(f"  {len(stations)} stations")
