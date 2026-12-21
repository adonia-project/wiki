import geopandas as gpd
import pandas as pd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Find all hub stations (same name on 2+ lines) and check if they're actually
# at the same physical location (within 50m of each other)
print("=== HUB STATION LOCATION AUDIT ===")
print("(Checking if same-named stations across lines are actually at the same place)\n")

name_groups = {}
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name not in name_groups:
        name_groups[name] = []
    name_groups[name].append(row)

problems = []
for name, group in sorted(name_groups.items()):
    if len(group) < 2:
        continue
    
    # Get lines and coordinates
    lines_info = []
    for row in group:
        lc = str(row.get('line_code', '')).strip()
        sid = str(row.get('station_id', '')).strip()
        ward = str(row.get('ward', '')).strip()
        x = row.geometry.x
        y = row.geometry.y
        lines_info.append((lc, sid, ward, x, y))
    
    # Check pairwise distances
    all_same = True
    max_dist = 0
    for i in range(len(lines_info)):
        for j in range(i+1, len(lines_info)):
            lc1, sid1, ward1, x1, y1 = lines_info[i]
            lc2, sid2, ward2, x2, y2 = lines_info[j]
            dist = ((x1-x2)**2 + (y1-y2)**2)**0.5
            dist_m = dist * 111000
            if dist_m > 50:  # more than 50m apart
                all_same = False
                max_dist = max(max_dist, dist_m)
    
    if not all_same:
        problems.append((name, lines_info, max_dist))
        wards = set(info[2] for info in lines_info)
        print(f"  PROBLEM: {name}")
        for lc, sid, ward, x, y in lines_info:
            print(f"    {lc} {sid}: ward={ward} ({x:.4f}, {y:.4f})")
        print(f"    Max distance: {max_dist:.0f}m")
        print()

print(f"\n=== SUMMARY ===")
print(f"Total hub names: {sum(1 for g in name_groups.values() if len(g) >= 2)}")
print(f"Problems found: {len(problems)}")

# Fix: For each problem, rename the station that's NOT at the main location
# The "main" location is the one with the most lines or the original station
print("\n=== FIXING PROBLEM HUBS ===")

original_prefixes = {'M', 'Z', 'T', 'A', 'B', 'K'}
original_special = {'C01', 'S01', 'S02', 'S03', 'S04', 'I01', 'I02', 'I03', 'I04', 'R01'}

def is_original(sid):
    s = str(sid).strip()
    if s in original_special:
        return True
    if len(s) >= 3 and s[0] in original_prefixes and s[1:3].isdigit():
        return True
    return False

# Creative name pool for renamed stations
fix_names = [
    ("Kasumigaseki", "霞が関"), ("Shimbashi", "新橋"), ("Toranomon", "虎ノ門"),
    ("Sakuradamon", "桜田門"), ("Kandabashi", "神田橋"), ("Nijubashi", "二重橋"),
    ("Sotobori", "外堀"), ("Hanzomon", "半蔵門"), ("Kioicho", "紀尾井町"),
    ("Nagatacho", "永田町"), ("Tameikesannoh", "溜池山王"), ("Roppongi", "六本木"),
    ("Akasaka", "赤坂"), ("Yotsuya", "四谷"), ("Ichigaya", "市谷"),
    ("Iidabashi", "飯田橋"), ("Kudanshita", "九段下"), ("Jimbocho", "神保町"),
    ("Ochanomizu", "御茶ノ水"), ("Awajicho", "淡路町"), ("Ogawamachi", "小川町"),
    ("Kasuga", "春日"), ("Suidobashi", "水道橋"), ("Ikebukuro", "池袋"),
    ("Mejiro", "目白"), ("Takadanobaba", "高田馬場"), ("Shin-Okubo", "新大久保"),
    ("Okubo", "大久保"), ("Yoyogi", "代々木"), ("Sangenjaya", "三軒茶屋"),
    ("Ebisu", "恵比寿"), ("Meguro", "目黒"), ("Gotanda", "五反田"),
    ("Osaki", "大崎"), ("Shinagawa", "品川"), ("Sengakuji", "泉岳寺"),
    ("Takanawa", "高輪"), ("Hamamatsucho", "浜松町"), ("Daimon", "大門"),
    ("Shibaura", "芝浦"), ("Tamachi", "田町"), ("Mita", "三田"),
    ("Tsukiji", "築地"), ("Shintomicho", "新富町"), ("Kyobashi", "京橋"),
    ("Ginza", "銀座"), ("Higashi-Ginza", "東銀座"), ("Shiodome", "汐留"),
    ("Hatchobori", "八丁堀"), ("Tsukishima", "月島"), ("Kachidoki", "勝どき"),
    ("Hamacho", "浜町"), ("Ningyocho", "人形町"), ("Suitengumae", "水天宮前"),
    ("Monzen-Nakacho", "門前仲町"), ("Kiyosumi", "清澄"), ("Ryogoku", "両国"),
    ("Kinshicho", "錦糸町"), ("Yotsugi", "四ツ木"), ("Aoto", "青戸"),
    ("Shibamata", "柴又"), ("Nishiarai", "西新井"), ("Senju", "千住"),
    ("Karuizawa", "軽井沢"), ("Nakata", "中田"), ("Fujimi", "富士見"),
    ("Midori", "緑"), ("Niji", "虹"), ("Ryusei", "流星"),
    ("Hokuto", "北斗"), ("Hoshi", "星"), ("Inazuma", "稲妻"),
    ("Kaminari", "雷"), ("Taka", "鷹"), ("Washi", "鷲"),
    ("Tsuru", "鶴"), ("Kame", "亀"), ("Koi", "鯉"),
    ("Sazae", "榔"), ("Hotate", "帆立"), ("Hamaguri", "蛤"),
    ("Ame", "雨"), ("Kumo", "雲"), ("Yuki", "雪"),
    ("Kobai", "紅梅"), ("Tatsuta", "竜田"), ("Michinoku", "陸奥"),
    ("Kumori", "曇り"), ("Higan", "彼岸"), ("Setsubun", "節分"),
    ("Tanabata", "七夕"), ("Geshi", "夏至"), ("Shunbun", "春分"),
    ("Shuubun", "秋分"), ("Toji", "冬至"), ("Homura", "焔"),
    ("Tsuchi", "土"), ("Iwa", "岩"), ("Tetsu", "鉄"),
    ("Kaze", "風"), ("Mizu", "水"), ("Hikari", "光"),
    ("Yami", "闇"), ("Kage", "影"), ("Koe", "声"),
    ("Tsuki", "月"), ("Hana", "花"), ("Nagisa", "渚"),
    ("Koen", "公園"), ("Bashi", "橋"), ("Gawa", "川"),
    ("Yama", "山"), ("Jima", "島"), ("Onsen", "温泉"),
    ("Dori", "通"), ("Kado", "門"), ("Mon", "門"),
    ("Sato", "里"), ("Mura", "村"), ("Mori", "森"),
    ("Ike", "池"), ("Tani", "谷"), ("Nishi", "西"),
    ("Higashi", "東"), ("Minami", "南"), ("Kita", "北"),
    ("Kami", "上"), ("Shimo", "下"), ("Naka", "中"),
    ("Shin", "新"), ("Hon", "本"), ("Dai", "大"),
    ("Shou", "小"), ("Sakaki", "榊"), ("Katsura", "桂"),
    ("Wakaba", "若葉"), ("Kogane", "黄金"), ("Sazanka", "山茶花"),
    ("Himawari", "向日葵"), ("Karako", "唐子"), ("Beni", "紅"),
    ("Murasaki", "紫"), ("Shiranui", "不知火"), ("Akatsuki", "暁"),
    ("Asagiri", "朝霧"), ("Shimizu", "清水"), ("Kouzuki", "上月"),
    ("Hiiragi", "柊"), ("Kikyo", "桔梗"), ("Suzuran", "鈴蘭"),
    ("Ajisai", "紫陽花"), ("Fuyo", "芙蓉"), ("Kuchinashi", "梔子"),
    ("Gyokuran", "玉蘭"), ("Nanten", "南天"), ("Kaikou", "海光"),
    ("Seiryou", "清涼"), ("Suiren", "睡蓮"), ("Renge", "蓮華"),
    ("Ohara", "大原"), ("Ushio", "潮"), ("Nami", "波"),
    ("Sazanami", "漣"), ("Kuroshio", "黒潮"), ("Shiokaze", "潮風"),
    ("Hamakaze", "浜風"), ("Akikaze", "秋風"), ("Harukaze", "春風"),
    ("Matsukaze", "松風"), ("Yamakaze", "山風"), ("Asakaze", "朝風"),
    ("Yumihari", "弓張"), ("Hotaru", "蛍"), ("Kawasemi", "翡翠"),
    ("Tsubame", "燕"), ("Uguisu", "鶯"), ("Shirauo", "白魚"),
    ("Kannabi", "神奈備"), ("Iwakura", "磐座"), ("Himorogi", "神籬"),
    ("Yorishiro", "依代"), ("Tamagaki", "玉垣"), ("Shimenawa", "注連縄"),
    ("Kagura", "神楽"), ("Gagaku", "雅楽"), ("Shigin", "詩吟"),
    ("Nakamori", "中森"), ("Shukuba", "宿場"), ("Kaido", "街道"),
    ("Kuninushi", "国主"), ("Amadera", "天寺"), ("Gorinsan", "降臨山"),
    ("Inoko", "亥の子"), ("Tanren", "鍛錬"), ("Marebito", "稀人"),
    ("Amatsumara", "天津麻羅"), ("Yurumi", "緩み"), ("Tetsukage", "鉄蔭"),
    ("Ninigi", "瓊瓊杵"), ("Susanowa", "嵐羽"), ("Amedama", "天玉"),
    ("Shigetomo", "重友"), ("Shigetada", "重忠"), ("Ichimatsu", "一松"),
    ("Kamigata", "上方"), ("Ogasawara", "小笠原"), ("Kofukuji", "光福寺"),
    ("Shohei", "昌平"), ("Morinomiya", "森宮"), ("Settsu", "摂津"),
    ("Shirakawa", "白川"), ("Takigawa", "滝川"), ("Koryu", "広龍"),
    ("Garyu", "我龍"), ("Soryu", "蒼龍"), ("Kairyu", "海龍"),
    ("Hiryu", "飛龍"), ("Tenkyo", "天鏡"), ("Ryubi", "竜尾"),
    ("Asuka", "飛鳥"), ("Ryushutsu", "竜出"), ("Kifune", "貴船"),
    ("Kurama", "鞍馬"), ("Atago", "愛宕"), ("Hachiman", "八幡"),
    ("Tenman", "天満"), ("Kitano", "北野"), ("Yoshida", "吉田"),
    ("Hamada", "浜田"), ("Nishida", "西田"), ("Yamada", "山田"),
    ("Kobai", "紅梅"), ("Enkan", "円環"), ("Rakuan", "楽庵"),
    ("Zuisen", "瑞泉"), ("Kokou", "孤高"), ("Zenrin", "禅林"),
    ("Gokuraku", "極楽"), ("Shippou", "七宝"), ("Shion", "潮音"),
    ("Kaiou", "海王"), ("Rinjou", "林城"), ("Tengai", "天蓋"),
    ("Bun'ya", "文屋"), ("Koumyou", "光明"), ("Eikou", "栄光"),
    ("Seidou", "清澄"), ("Suimei", "翠明"), ("Karin", "花林"),
    ("Goban", "碁盤"), ("Shikimi", "樒"), ("Mokkou", "木香"),
    ("Byakudou", "白檀"), ("Reimei", "黎明"), ("Houjou", "方丈"),
    ("Seison", "清尊"), ("Toyokawa", "豊川"), ("Shimizu-bashi", "清水橋"),
    ("Katsura-bashi", "桂橋"), ("Nagisa-bashi", "渚橋"), ("Garyu-bashi", "我龍橋"),
    ("Koryu-bashi", "広龍橋"), ("Kairyu-bashi", "海龍橋"), ("Hiryu-bashi", "飛龍橋"),
    ("Asuka-yama", "飛鳥山"), ("Kiso-bashi", "木曽橋"), ("Kashi-gawa", "樫川"),
]

# Get used names
used = set()
for _, row in stations.iterrows():
    used.add(str(row.get('name_en', '')).strip())

import random
random.seed(789)
available = [(en, jp) for en, jp in fix_names if en.strip() not in used]
random.shuffle(available)

renamed = 0
for name, lines_info, max_dist in problems:
    # Find the "main" station — the original one if any
    main_idx = None
    for lc, sid, ward, x, y in lines_info:
        if is_original(sid):
            # Find this station in the GeoDataFrame
            mask = stations['station_id'].astype(str).str.strip() == sid
            matches = stations[mask]
            if len(matches) > 0:
                main_idx = matches.index[0]
                main_x, main_y = x, y
                break
    
    if main_idx is None:
        # No original — use the one with highest sequence (most central)
        main_idx = None
        main_x, main_y = lines_info[0][3], lines_info[0][4]
        mask = stations['name_en'].astype(str).str.strip() == name
        matches = stations[mask]
        if len(matches) > 0:
            main_idx = matches.index[0]
    
    if main_idx is None:
        continue
    
    # Rename all OTHER stations with this name that are >50m from the main
    mask = stations['name_en'].astype(str).str.strip() == name
    for idx in stations[mask].index:
        if idx == main_idx:
            continue
        row = stations.loc[idx]
        dist = ((row.geometry.x - main_x)**2 + (row.geometry.y - main_y)**2)**0.5 * 111000
        if dist > 50:
            old_name = str(row.get('name_en', ''))
            if len(available) > 0:
                new_en, new_jp = available.pop()
                # Add suffix to distinguish
                stations.at[idx, 'name_en'] = new_en
                stations.at[idx, 'name_jp'] = new_jp
                renamed += 1
                lc = str(row.get('line_code', '')).strip()
                sid = str(row.get('station_id', '')).strip()
                print(f"  RENAME: {lc} {sid}: {old_name} -> {new_en} ({dist:.0f}m from main)")

print(f"\nRenamed {renamed} mislocated hub stations")

# Fix sequences
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

# Verify
print("\n=== VERIFICATION ===")
name_groups2 = {}
for _, row in stations.iterrows():
    n = str(row.get('name_en', '')).strip()
    if n not in name_groups2:
        name_groups2[n] = []
    name_groups2[n].append(row)

remaining_problems = 0
for n, g in name_groups2.items():
    if len(g) < 2:
        continue
    for i in range(len(g)):
        for j in range(i+1, len(g)):
            d = g[i].geometry.distance(g[j].geometry) * 111000
            if d > 50:
                remaining_problems += 1
                print(f"  STILL PROBLEM: {n} — {g[i]['line_code']} vs {g[j]['line_code']} ({d:.0f}m)")

if remaining_problems == 0:
    print("  All hub stations at same location!")

# Check duplicates on same line
print("\n=== DUPLICATES ON SAME LINE ===")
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

print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
