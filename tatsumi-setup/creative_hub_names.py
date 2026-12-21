import geopandas as gpd
import pandas as pd
import sys, random
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

random.seed(123)

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Original station IDs — never rename these
original_prefixes = {'M', 'Z', 'T', 'A', 'B', 'K'}
original_special = {'C01', 'S01', 'S02', 'S03', 'S04', 'I01', 'I02', 'I03', 'I04', 'R01'}

def is_original(sid):
    s = str(sid).strip()
    if s in original_special:
        return True
    if len(s) >= 3 and s[0] in original_prefixes and s[1:3].isdigit():
        return True
    return False

# Ward/municipality names that should NOT be used as station names
generic_names = {
    'Chiyoda', 'Minato', 'Tama', 'Minami', 'Kita', 'Higashi', 'Nishi',
    'Nagata', 'Sugamo', 'Rokumanji', 'Yanagimoto', 'Terao', 'Chuo',
    'Shibuya', 'Shinjuku', 'Shinagawa', 'Nakano', 'Sakura', 'Kanda',
    'Hineno', 'Tamade', 'Aoi', 'Okami', 'Mitsu-Minato', 'Karasaki',
    'Shigenobu', 'Tobe', 'Hojo', 'Kawauchi', 'Takahama', 'Habu',
    'Ishite', 'Yodo', 'Gomyo', 'Asami', 'Takanoko', 'Masaki',
    'Yuyama', 'Sugisawa', 'Kume', 'Ueno', 'Iwaida',
}

# Creative place names — sound like real Japanese neighborhoods
# Drawn from Okaiken mythology, nature, architecture, history
creative_names = [
    # Mythology-derived
    ("Kuninushi-cho", "国主町"), ("Amadera-machi", "天寺町"), ("Gorinsan-cho", "降臨山町"),
    ("Inoko-machi", "亥の子町"), ("Tanren-cho", "鍛錬町"), ("Marebito-cho", "稀人町"),
    ("Amatsumara-machi", "天津麻羅町"), ("Yurumi-cho", "緩み町"), ("Tetsukage-machi", "鉄蔭町"),
    ("Ninigi-cho", "瓊瓊杵町"), ("Susanowa-machi", "嵐羽町"), ("Amedama-cho", "天玉町"),
    # History-derived
    ("Shigetomo-cho", "重友町"), ("Shigetada-machi", "重忠町"), ("Ichimatsu-cho", "一松町"),
    ("Kamigata-machi", "上方町"), ("Ogasawara-cho", "小笠原町"), ("Kofukuji-machi", "光福寺町"),
    ("Shohei-cho", "昌平町"), ("Morinomiya-machi", "森宮町"), ("Settsu-cho", "摂津町"),
    ("Shirakawa-machi", "白川町"), ("Takigawa-cho", "滝川町"),
    # Geography-derived
    ("Koryu-cho", "広龍町"), ("Garyu-machi", "我龍町"), ("Soryu-cho", "蒼龍町"),
    ("Kairyu-machi", "海龍町"), ("Hiryu-cho", "飛龍町"), ("Tenkyo-machi", "天鏡町"),
    ("Ryubi-cho", "竜尾町"), ("Asuka-machi", "飛鳥町"), ("Ryushutsu-cho", "竜出町"),
    # Nature/seasons
    ("Sakaki-cho", "榊町"), ("Katsura-machi", "桂町"), ("Wakaba-cho", "若葉町"),
    ("Kogane-machi", "黄金町"), ("Sazanka-cho", "山茶花町"), ("Himawari-machi", "向日葵町"),
    ("Karako-cho", "唐子町"), ("Beni-machi", "紅町"), ("Murasaki-cho", "紫町"),
    ("Shiranui-machi", "不知火町"), ("Akatsuki-cho", "暁町"), ("Tatsuta-machi", "竜田町"),
    ("Asagiri-cho", "朝霧町"), ("Komorebi-machi", "木漏れ日町"), ("Karako-machi", "唐子町"),
    ("Nagisa-cho", "渚町"), ("Shiomi-machi", "潮見町"), ("Arashiyama-cho", "嵐山町"),
    ("Shimizu-cho", "清水町"), ("Kouzuki-machi", "上月町"), ("Hiiragi-cho", "柊町"),
    ("Kikyo-machi", "桔梗町"), ("Suzuran-cho", "鈴蘭町"), ("Ajisai-machi", "紫陽花町"),
    ("Fuyo-cho", "芙蓉町"), ("Kuchinashi-machi", "梔子町"), ("Gyokuran-cho", "玉蘭町"),
    ("Nanten-machi", "南天町"), ("Kaikou-cho", "海光町"), ("Seiryou-machi", "清涼町"),
    ("Suiren-cho", "睡蓮町"), ("Renge-machi", "蓮華町"), ("Ohara-cho", "大原町"),
    ("Ushio-machi", "潮町"), ("Nami-cho", "波町"), ("Sazanami-machi", "漣町"),
    ("Kuroshio-cho", "黒潮町"), ("Shiokaze-machi", "潮風町"), ("Hamakaze-cho", "浜風町"),
    ("Akikaze-machi", "秋風町"), ("Harukaze-cho", "春風町"), ("Matsukaze-machi", "松風町"),
    ("Yamakaze-cho", "山風町"), ("Asakaze-machi", "朝風町"), ("Yumihari-cho", "弓張町"),
    ("Hotaru-machi", "蛍町"), ("Kawasemi-cho", "翡翠町"), ("Tsubame-machi", "燕町"),
    ("Uguisu-cho", "鶯町"), ("Shirauo-machi", "白魚町"),
    # Architecture/infrastructure
    ("Kannabi-cho", "神奈備町"), ("Iwakura-machi", "磐座町"), ("Himorogi-cho", "神籬町"),
    ("Yorishiro-machi", "依代町"), ("Tamagaki-cho", "玉垣町"), ("Shimenawa-machi", "注連縄町"),
    ("Kagura-cho", "神楽町"), ("Gagaku-machi", "雅楽町"), ("Shigin-cho", "詩吟町"),
    ("Kado-machi", "門町"), ("Nakamori-cho", "中森町"), ("Shukuba-machi", "宿場町"),
    ("Kaido-cho", "街道町"), ("Rinjou-machi", "林城町"), ("Tengai-cho", "天蓋町"),
    ("Bun'ya-machi", "文屋町"), ("Koumyou-cho", "光明町"), ("Eikou-machi", "栄光町"),
    ("Seidou-cho", "清澄町"), ("Suimei-machi", "翠明町"), ("Karin-cho", "花林町"),
    ("Goban-machi", "碁盤町"), ("Shikimi-cho", "樒町"), ("Mokkou-machi", "木香町"),
    ("Byakudou-cho", "白檀町"), ("Kurama-machi", "鞍馬町"), ("Kifune-cho", "貴船町"),
    ("Atago-machi", "愛宕町"), ("Hachiman-cho", "八幡町"), ("Tenman-machi", "天満町"),
    ("Kitano-cho", "北野町"), ("Yoshida-machi", "吉田町"), ("Hamada-cho", "浜田町"),
    ("Nishida-machi", "西田町"), ("Yamada-cho", "山田町"), ("Mori-machi", "森町"),
    ("Ike-cho", "池町"), ("Tani-machi", "谷町"), ("Sato-cho", "里町"),
    ("Mura-machi", "村町"), ("Enkan-cho", "円環町"), ("Rakuan-machi", "楽庵町"),
    ("Zuisen-cho", "瑞泉町"), ("Kokou-machi", "孤高町"), ("Zenrin-cho", "禅林町"),
    ("Gokuraku-machi", "極楽町"), ("Shippou-cho", "七宝町"), ("Shion-machi", "潮音町"),
    ("Kaiou-cho", "海王町"), ("Reimei-machi", "黎明町"), ("Houjou-cho", "方丈町"),
    ("Seison-machi", "清尊町"), ("Kouzuki-cho", "上月町"), ("Goban-cho", "碁盤町"),
    ("Tsurigane-machi", "吊鐘町"), ("Kinsuta-cho", "金鬢町"), ("Ranmaru-machi", "蘭丸町"),
    ("Kumori-cho", "曇り町"), ("Higan-machi", "彼岸町"), ("Michinoku-cho", "陸奥町"),
    ("Toyokawa-cho", "豊川町"), ("Shion-cho", "潮音町"), ("Kaiou-machi", "海王町"),
    ("Reimei-cho", "黎明町"), ("Houjou-machi", "方丈町"), ("Seison-cho", "清尊町"),
    ("Setsubun-machi", "節分町"), ("Tanabata-cho", "七夕町"), ("O-bon-machi", "お盆町"),
    ("Toji-cho", "冬至町"), ("Shunbun-machi", "春分町"), ("Shuubun-cho", "秋分町"),
    ("Geshi-machi", "夏至町"), ("Donto-cho", "冬至町"), ("Higan-cho", "彼岸町"),
    ("Beni-cho", "紅町"), ("Karin-machi", "花林町"), ("Goban-machi", "碁盤町"),
    ("Homura-cho", "焔町"), ("Tsuchi-machi", "土町"), ("Iwa-cho", "岩町"),
    ("Tetsu-machi", "鉄町"), ("Kaze-cho", "風町"), ("Mizu-machi", "水町"),
    ("Hikari-cho", "光町"), ("Yami-machi", "闇町"), ("Kage-cho", "影町"),
    ("Koe-machi", "声町"), ("Tsuki-cho", "月町"), ("Hana-machi", "花町"),
    ("Nagisa-machi", "渚町"), ("Koen-cho", "公園町"), ("Bashi-machi", "橋町"),
    ("Gawa-cho", "川町"), ("Yama-machi", "山町"), ("Jima-cho", "島町"),
    ("Onsen-machi", "温泉町"), ("Dori-cho", "通町"), ("Kado-cho", "門町"),
    ("Mon-machi", "門町"), ("Sato-machi", "里町"), ("Mura-cho", "村町"),
    ("Mori-cho", "森町"), ("Ike-machi", "池町"), ("Tani-cho", "谷町"),
    ("Nishi-cho", "西町"), ("Higashi-machi", "東町"), ("Minami-cho", "南町"),
    ("Kita-machi", "北町"), ("Kami-cho", "上町"), ("Shimo-machi", "下町"),
    ("Naka-cho", "中町"), ("Shin-cho", "新町"), ("Hon-machi", "本町"),
    ("Kyu-machi", "旧町"), ("Dai-cho", "大町"), ("Shou-machi", "小町"),
    # More compound geography
    ("Kiso-bashi", "木曽橋"), ("Kashi-gawa", "樫川"), ("Asuka-yama", "飛鳥山"),
    ("Ryubi-cho", "竜尾町"), ("Garyu-bashi", "我龍橋"), ("Koryu-gawa", "広龍川"),
    ("Soryu-cho", "蒼龍町"), ("Kairyu-bashi", "海龍橋"), ("Hiryu-machi", "飛龍町"),
    ("Tenkyo-cho", "天鏡町"), ("Mugishima-cho", "麦島町"), ("Nagashima-machi", "長島町"),
    ("Tamashima-cho", "玉島町"), ("Ryubi-machi", "竜尾町"),
    ("Nagisa-bashi", "渚橋"), ("Shiomi-cho", "潮見町"), ("Katsura-bashi", "桂橋"),
    ("Shimizu-machi", "清水町"), ("Kouzuki-machi", "上月町"),
    ("Kobai-cho", "紅梅町"), ("Enkan-machi", "円環町"), ("Rakuan-cho", "楽庵町"),
    ("Seison-machi", "清尊町"), ("Kokou-cho", "孤高町"), ("Zuisen-machi", "瑞泉町"),
    ("Zenrin-machi", "禅林町"), ("Gokuraku-cho", "極楽町"), ("Shippou-machi", "七宝町"),
    ("Shion-cho", "潮音町"), ("Kaiou-machi", "海王町"), ("Rinjou-cho", "林城町"),
    ("Tengai-machi", "天蓋町"), ("Bun'ya-cho", "文屋町"), ("Koumyou-machi", "光明町"),
    ("Eikou-cho", "栄光町"), ("Seidou-machi", "清澄町"), ("Suimei-cho", "翠明町"),
    ("Karin-machi", "花林町"), ("Goban-cho", "碁盤町"), ("Shikimi-machi", "樒町"),
    ("Mokkou-cho", "木香町"), ("Byakudou-machi", "白檀町"), ("Kurama-cho", "鞍馬町"),
    ("Kifune-machi", "貴船町"), ("Atago-cho", "愛宕町"), ("Hachiman-machi", "八幡町"),
    ("Tenman-cho", "天満町"), ("Kitano-machi", "北野町"), ("Yoshida-cho", "吉田町"),
    ("Hamada-machi", "浜田町"), ("Nishida-cho", "西田町"), ("Yamada-machi", "山田町"),
    ("Mori-cho", "森町"), ("Ike-machi", "池町"), ("Tani-machi", "谷町"),
    ("Sato-machi", "里町"), ("Mura-machi", "村町"),
    ("Homura-machi", "焔町"), ("Tsuchi-cho", "土町"), ("Iwa-machi", "岩町"),
    ("Tetsu-cho", "鉄町"), ("Kaze-machi", "風町"), ("Mizu-cho", "水町"),
    ("Hikari-machi", "光町"), ("Yami-cho", "闇町"), ("Kage-machi", "影町"),
    ("Koe-cho", "声町"), ("Tsuki-machi", "月町"), ("Hana-cho", "花町"),
    ("Nagisa-cho", "渚町"), ("Koen-machi", "公園町"), ("Bashi-cho", "橋町"),
    ("Gawa-machi", "川町"), ("Yama-cho", "山町"), ("Jima-machi", "島町"),
    ("Onsen-cho", "温泉町"), ("Dori-machi", "通町"),
    ("Kiso-bashi", "木曽橋"), ("Kashi-gawa", "樫川"), ("Asuka-yama", "飛鳥山"),
    ("Garyu-bashi", "我龍橋"), ("Koryu-gawa", "広龍川"), ("Soryu-machi", "蒼龍町"),
    ("Kairyu-bashi", "海龍橋"), ("Hiryu-cho", "飛龍町"), ("Tenkyo-machi", "天鏡町"),
    ("Mugishima-machi", "麦島町"), ("Nagashima-cho", "長島町"), ("Tamashima-machi", "玉島町"),
    ("Nagisa-bashi", "渚橋"), ("Shiomi-machi", "潮見町"), ("Katsura-bashi", "桂橋"),
    ("Shimizu-cho", "清水町"), ("Kobai-machi", "紅梅町"),
    ("Kumori-machi", "曇り町"), ("Higan-cho", "彼岸町"), ("Michinoku-machi", "陸奥町"),
    ("Toyokawa-machi", "豊川町"), ("Setsubun-cho", "節分町"), ("Tanabata-machi", "七夕町"),
    ("O-bon-cho", "お盆町"), ("Toji-machi", "冬至町"), ("Shunbun-cho", "春分町"),
    ("Shuubun-machi", "秋分町"), ("Geshi-cho", "夏至町"), ("Donto-machi", "冬至町"),
    ("Beni-machi", "紅町"), ("Karin-cho", "花林町"),
    ("Tatsuta-cho", "竜田町"), ("Michinoku-machi", "陸奥町"),
    ("Nami-machi", "波町"), ("Sazanami-cho", "漣町"), ("Kuroshio-machi", "黒潮町"),
    ("Shiokaze-cho", "潮風町"), ("Hamakaze-machi", "浜風町"), ("Akikaze-cho", "秋風町"),
    ("Harukaze-machi", "春風町"), ("Matsukaze-cho", "松風町"), ("Yamakaze-machi", "山風町"),
    ("Asakaze-cho", "朝風町"), ("Yumihari-machi", "弓張町"), ("Hotaru-cho", "蛍町"),
    ("Kawasemi-machi", "翡翠町"), ("Tsubame-cho", "燕町"), ("Uguisu-machi", "鶯町"),
    ("Shirauo-cho", "白魚町"), ("Kogane-cho", "黄金町"), ("Sazanka-machi", "山茶花町"),
    ("Himawari-cho", "向日葵町"), ("Aogiri-machi", "青桐町"), ("Wakaba-machi", "若葉町"),
    ("Karako-machi", "唐子町"), ("Shiranui-cho", "不知火町"), ("Ranmaru-cho", "蘭丸町"),
    ("Akatsuki-machi", "暁町"), ("Asagiri-machi", "朝霧町"), ("Komorebi-cho", "木漏れ日町"),
    ("Arashiyama-machi", "嵐山町"), ("Ohara-machi", "大原町"), ("Ushio-cho", "潮町"),
    ("Iwakura-cho", "磐座町"), ("Himorogi-machi", "神籬町"), ("Yorishiro-cho", "依代町"),
    ("Tamagaki-machi", "玉垣町"), ("Shimenawa-cho", "注連縄町"), ("Kagura-machi", "神楽町"),
    ("Gagaku-cho", "雅楽町"), ("Shigin-machi", "詩吟町"), ("Nakamori-machi", "中森町"),
    ("Shukuba-cho", "宿場町"), ("Kaido-machi", "街道町"),
    ("Kannabi-machi", "神奈備町"), ("Houjou-machi", "方丈町"),
    ("Reimei-cho", "黎明町"), ("Seison-cho", "清尊町"), ("Zuisen-machi", "瑞泉町"),
    ("Kokou-machi", "孤高町"), ("Zenrin-machi", "禅林町"), ("Gokuraku-machi", "極楽町"),
    ("Shippou-cho", "七宝町"), ("Shion-machi", "潮音町"), ("Kaiou-cho", "海王町"),
    ("Rinjou-machi", "林城町"), ("Tengai-machi", "天蓋町"), ("Bun'ya-machi", "文屋町"),
    ("Koumyou-cho", "光明町"), ("Eikou-machi", "栄光町"), ("Seidou-cho", "清澄町"),
    ("Suimei-machi", "翠明町"), ("Goban-machi", "碁盤町"), ("Shikimi-machi", "樒町"),
    ("Mokkou-cho", "木香町"), ("Byakudou-cho", "白檀町"), ("Kurama-machi", "鞍馬町"),
    ("Kifune-machi", "貴船町"), ("Atago-cho", "愛宕町"), ("Hachiman-machi", "八幡町"),
    ("Tenman-machi", "天満町"), ("Kitano-machi", "北野町"), ("Yoshida-cho", "吉田町"),
    ("Hamada-machi", "浜田町"), ("Nishida-cho", "西田町"), ("Yamada-cho", "山田町"),
]

# Get used names
used = set()
for _, row in stations.iterrows():
    used.add(str(row.get('name_en', '')).strip())

# Filter available
available = [(en, jp) for en, jp in creative_names if en.strip() not in used]
random.shuffle(available)

print(f"Available creative names: {len(available)}")

# Find all stations that need renaming
# 1. Non-original stations with generic (ward/municipality) names
# 2. Duplicate names on the same line
renamed = 0
for idx, row in stations.iterrows():
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    lc = str(row.get('line_code', '')).strip()
    
    if is_original(sid):
        continue  # never rename originals
    
    needs_rename = False
    if name in generic_names:
        needs_rename = True
    if name == 'Okami':
        needs_rename = True
    
    # Check for duplicate names on same line
    if not needs_rename:
        same_line = stations[stations['line_code'].astype(str).str.strip() == lc]
        same_name = same_line[same_line['name_en'].astype(str).str.strip() == name]
        if len(same_name) > 1:
            # Only rename the non-original ones
            for _, s in same_name.iterrows():
                if not is_original(s.get('station_id', '')):
                    if s.name == idx:
                        needs_rename = True
                        break
    
    if needs_rename and len(available) > 0:
        new_en, new_jp = available.pop()
        stations.at[idx, 'name_en'] = new_en
        stations.at[idx, 'name_jp'] = new_jp
        renamed += 1
        print(f"  {sid} ({lc}): {name} -> {new_en}")

print(f"\nRenamed {renamed} stations")

# Fix sequences
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

# Print hub summary
print("\n=== HUB STATIONS ===")
name_lines = {}
for _, row in stations.iterrows():
    name = str(row.get('name_en', ''))
    lc = str(row.get('line_code', '')).strip()
    if name not in name_lines:
        name_lines[name] = set()
    name_lines[name].add(lc)

for name, lcs in sorted(name_lines.items()):
    if len(lcs) >= 2:
        print(f"  {name}: {', '.join(sorted(lcs))}")

# Check for remaining duplicates on same line
print("\n=== REMAINING DUPLICATES ===")
found_dups = False
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        found_dups = True
        for _, row in dups.sort_values('name_en').iterrows():
            print(f"  {lc}: {row['name_en']} ({row['station_id']})")
if not found_dups:
    print("  None!")

print(f"\nTotal stations: {len(stations)}")
stations.to_file(path, driver='GPKG')
print("Saved")
