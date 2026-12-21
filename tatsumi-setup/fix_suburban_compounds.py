import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Original station IDs — never rename
original_prefixes = {'M', 'Z', 'T', 'A', 'B', 'K'}
original_special = {'C01', 'S01', 'S02', 'S03', 'S04', 'I01', 'I02', 'I03', 'I04', 'R01'}

def is_original(sid):
    s = str(sid).strip()
    if s in original_special:
        return True
    if len(s) >= 3 and s[0] in original_prefixes and s[1:3].isdigit():
        return True
    return False

# Ward names that should be kept as station names (one per ward)
ward_names = {'Kita', 'Tatara', 'Kanda', 'Sakura', 'Nishi', 'Aoi', 'Chuo', 'Tamade',
    'Rokumanji', 'Sugamo', 'Nagata', 'Chiyoda', 'Yanagimoto', 'Minato', 'Minami',
    'Terao', 'Tama', 'Higashi', 'Uonuma', 'Hineno'}

# Municipality names that should be kept (one per municipality)
muni_names = {'Mitsu-Minato', 'Hojo', 'Shigenobu', 'Kawauchi', 'Tobe', 'Masaki',
    'Yuyama', 'Takanoko', 'Kume', 'Habu', 'Ishite', 'Takahama', 'Karasaki',
    'Sugisawa', 'Asami', 'Iwaida', 'Gomyo', 'Yodo'}

# Find all stations with "Town-XX" or "Muni-XX" pattern (not original, not the one ward/muni name)
print("=== SUBURBAN COMPOUND NAMES TO FIX ===")
to_fix = []
for idx, row in stations.iterrows():
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    
    if is_original(sid):
        continue
    if name in ward_names or name in muni_names:
        continue  # keep the one station that carries the municipality name
    
    # Check if it's a "Town-XX" compound name (municipality prefix + suffix)
    for muni in muni_names:
        if name.startswith(muni + '-') and name != muni:
            to_fix.append((idx, sid, name, row.get('line_code', '')))
            break
    # Also check ward compound names
    for ward in ward_names:
        if name.startswith(ward + '-') and name != ward:
            to_fix.append((idx, sid, name, row.get('line_code', '')))
            break

print(f"Found {len(to_fix)} stations to rename")

# Creative name pool for suburban stations
# These should sound like real Japanese neighborhoods names, not "Town-suffix"
creative = [
    ("Sakaki-cho", "榊町"), ("Katsura-machi", "桂町"), ("Wakaba-cho", "若葉町"),
    ("Kogane-machi", "黄金町"), ("Sazanka-cho", "山茶花町"), ("Himawari-machi", "向日葵町"),
    ("Karako-cho", "唐子町"), ("Beni-machi", "紅町"), ("Murasaki-cho", "紫町"),
    ("Shiranui-machi", "不知火町"), ("Akatsuki-cho", "暁町"), ("Tatsuta-machi", "竜田町"),
    ("Asagiri-cho", "朝霧町"), ("Komorebi-machi", "木漏れ日町"), ("Nagisa-cho", "渚町"),
    ("Shiomi-machi", "潮見町"), ("Arashiyama-cho", "嵐山町"), ("Shimizu-cho", "清水町"),
    ("Kouzuki-machi", "上月町"), ("Hiiragi-cho", "柊町"), ("Kikyo-machi", "桔梗町"),
    ("Suzuran-cho", "鈴蘭町"), ("Ajisai-machi", "紫陽花町"), ("Fuyo-cho", "芙蓉町"),
    ("Kuchinashi-machi", "梔子町"), ("Gyokuran-cho", "玉蘭町"), ("Nanten-machi", "南天町"),
    ("Kaikou-cho", "海光町"), ("Seiryou-machi", "清涼町"), ("Suiren-cho", "睡蓮町"),
    ("Renge-machi", "蓮華町"), ("Ohara-cho", "大原町"), ("Ushio-machi", "潮町"),
    ("Nami-cho", "波町"), ("Sazanami-machi", "漣町"), ("Kuroshio-cho", "黒潮町"),
    ("Shiokaze-machi", "潮風町"), ("Hamakaze-cho", "浜風町"), ("Akikaze-machi", "秋風町"),
    ("Harukaze-cho", "春風町"), ("Matsukaze-machi", "松風町"), ("Yamakaze-cho", "山風町"),
    ("Asakaze-machi", "朝風町"), ("Yumihari-cho", "弓張町"), ("Hotaru-machi", "蛍町"),
    ("Kawasemi-cho", "翡翠町"), ("Tsubame-machi", "燕町"), ("Uguisu-cho", "鶯町"),
    ("Shirauo-machi", "白魚町"), ("Kannabi-cho", "神奈備町"), ("Iwakura-machi", "磐座町"),
    ("Himorogi-cho", "神籬町"), ("Yorishiro-machi", "依代町"), ("Kagura-cho", "神楽町"),
    ("Gagaku-machi", "雅楽町"), ("Nakamori-cho", "中森町"), ("Shukuba-machi", "宿場町"),
    ("Kaido-cho", "街道町"), ("Kuninushi-cho", "国主町"), ("Amadera-machi", "天寺町"),
    ("Gorinsan-cho", "降臨山町"), ("Inoko-machi", "亥の子町"), ("Tanren-cho", "鍛錬町"),
    ("Marebito-cho", "稀人町"), ("Amatsumara-machi", "天津麻羅町"), ("Yurumi-cho", "緩み町"),
    ("Tetsukage-machi", "鉄蔭町"), ("Ninigi-cho", "瓊瓊杵町"), ("Susanowa-machi", "嵐羽町"),
    ("Amedama-cho", "天玉町"), ("Shigetomo-cho", "重友町"), ("Shigetada-machi", "重忠町"),
    ("Ichimatsu-cho", "一松町"), ("Kamigata-machi", "上方町"), ("Ogasawara-cho", "小笠原町"),
    ("Kofukuji-machi", "光福寺町"), ("Shohei-cho", "昌平町"), ("Morinomiya-machi", "森宮町"),
    ("Settsu-cho", "摂津町"), ("Shirakawa-machi", "白川町"), ("Takigawa-cho", "滝川町"),
    ("Koryu-cho", "広龍町"), ("Garyu-machi", "我龍町"), ("Soryu-cho", "蒼龍町"),
    ("Kairyu-machi", "海龍町"), ("Hiryu-cho", "飛龍町"), ("Tenkyo-machi", "天鏡町"),
    ("Ryubi-cho", "竜尾町"), ("Asuka-machi", "飛鳥町"), ("Ryushutsu-cho", "竜出町"),
    ("Kifune-cho", "貴船町"), ("Kurama-machi", "鞍馬町"), ("Atago-cho", "愛宕町"),
    ("Hachiman-machi", "八幡町"), ("Tenman-cho", "天満町"), ("Kitano-machi", "北野町"),
    ("Yoshida-cho", "吉田町"), ("Hamada-machi", "浜田町"), ("Nishida-cho", "西田町"),
    ("Yamada-machi", "山田町"), ("Mori-machi", "森町"), ("Ike-cho", "池町"),
    ("Tani-machi", "谷町"), ("Sato-cho", "里町"), ("Mura-machi", "村町"),
    ("Kobai-cho", "紅梅町"), ("Enkan-machi", "円環町"), ("Rakuan-cho", "楽庵町"),
    ("Zuisen-machi", "瑞泉町"), ("Kokou-cho", "孤高町"), ("Zenrin-machi", "禅林町"),
    ("Gokuraku-cho", "極楽町"), ("Shippou-machi", "七宝町"), ("Shion-cho", "潮音町"),
    ("Kaiou-machi", "海王町"), ("Rinjou-cho", "林城町"), ("Tengai-machi", "天蓋町"),
    ("Bun'ya-cho", "文屋町"), ("Koumyou-machi", "光明町"), ("Eikou-cho", "栄光町"),
    ("Seidou-machi", "清澄町"), ("Suimei-cho", "翠明町"), ("Karin-cho", "花林町"),
    ("Goban-machi", "碁盤町"), ("Shikimi-cho", "樒町"), ("Mokkou-machi", "木香町"),
    ("Byakudou-cho", "白檀町"), ("Reimei-cho", "黎明町"), ("Houjou-machi", "方丈町"),
    ("Seison-cho", "清尊町"), ("Setsubun-machi", "節分町"), ("Tanabata-cho", "七夕町"),
    ("O-bon-machi", "お盆町"), ("Toji-cho", "冬至町"), ("Shunbun-machi", "春分町"),
    ("Shuubun-cho", "秋分町"), ("Geshi-machi", "夏至町"), ("Higan-cho", "彼岸町"),
    ("Homura-cho", "焔町"), ("Tsuchi-machi", "土町"), ("Iwa-cho", "岩町"),
    ("Tetsu-machi", "鉄町"), ("Kaze-cho", "風町"), ("Mizu-machi", "水町"),
    ("Hikari-cho", "光町"), ("Yami-machi", "闇町"), ("Kage-cho", "影町"),
    ("Koe-machi", "声町"), ("Tsuki-cho", "月町"), ("Hana-machi", "花町"),
    ("Koen-machi", "公園町"), ("Bashi-cho", "橋町"), ("Gawa-machi", "川町"),
    ("Yama-cho", "山町"), ("Jima-machi", "島町"), ("Onsen-cho", "温泉町"),
    ("Dori-machi", "通町"), ("Kado-cho", "門町"), ("Mon-machi", "門町"),
    ("Shimizu-bashi", "清水橋"), ("Katsura-bashi", "桂橋"), ("Nagisa-bashi", "渚橋"),
    ("Garyu-bashi", "我龍橋"), ("Koryu-bashi", "広龍橋"), ("Kairyu-bashi", "海龍橋"),
    ("Hiryu-bashi", "飛龍橋"), ("Asuka-yama", "飛鳥山"), ("Kiso-bashi", "木曽橋"),
    ("Kashi-gawa", "樫川"), ("Ryubi-cho", "竜尾町"),
    ("Kumori-cho", "曇り町"), ("Michinoku-machi", "陸奥町"), ("Toyokawa-machi", "豊川町"),
    ("Kumori-machi", "曇り町"), ("Michinoku-cho", "陸奥町"), ("Toyokawa-cho", "豊川町"),
]

# Get used names
used = set()
for _, row in stations.iterrows():
    used.add(str(row.get('name_en', '')).strip())

available = [(en, jp) for en, jp in creative if en.strip() not in used]

import random
random.seed(456)
random.shuffle(available)

print(f"Available creative names: {len(available)}")

renamed = 0
for idx, sid, old_name, lc in to_fix:
    if len(available) == 0:
        print("  OUT OF NAMES!")
        break
    new_en, new_jp = available.pop()
    stations.at[idx, 'name_en'] = new_en
    stations.at[idx, 'name_jp'] = new_jp
    renamed += 1
    print(f"  {sid} ({lc}): {old_name} -> {new_en}")

print(f"\nRenamed {renamed} stations")

# Fix sequences
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

# Check for duplicates
print("\n=== DUPLICATES ===")
found = False
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        found = True
        for _, row in dups.sort_values('name_en').iterrows():
            print(f"  {lc}: {row['name_en']} ({row['station_id']})")
if not found:
    print("  None!")

print(f"\nTotal stations: {len(stations)}")
stations.to_file(path, driver='GPKG')
print("Saved")
