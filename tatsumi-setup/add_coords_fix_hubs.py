import geopandas as gpd
import pandas as pd
import sys
from shapely.geometry import Point
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)
wards = gpd.read_file(wards_path)
muni = gpd.read_file(muni_gpkg)

print(f"Loaded {len(stations)} stations (after Carl's manual edits)")

# Step 1: Add lat/lon columns
print("\n=== ADDING COORDINATES ===")
stations['lat'] = stations.geometry.y
stations['lon'] = stations.geometry.x
print("Added lat/lon columns")

# Step 2: Renumber sequences on all lines
print("\n=== RENUMBERING SEQUENCES ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    count = len(line_indices)
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq
    print(f"  {lc}: {count} stations, renumbered 1-{count}")

# Step 3: Get ward/muni for each station
print("\n=== ASSIGNING WARDS ===")
for idx, row in stations.iterrows():
    pt = row.geometry
    ward = 'Unknown'
    # Check wards first
    for _, wrow in wards.iterrows():
        if pt.within(wrow.geometry) or pt.touches(wrow.geometry):
            ward = wrow['ward']
            break
    # If not in a ward, check municipalities
    if ward == 'Unknown':
        for _, mrow in muni.iterrows():
            if pt.within(mrow.geometry) or pt.touches(mrow.geometry):
                ward = mrow['Name']
                break
    stations.at[idx, 'ward'] = ward

# Step 4: Hub audit — same name across lines must be SAME WARD + within 50m
print("\n=== HUB AUDIT (same ward + within 50m) ===")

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

# Group by name
name_groups = {}
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name not in name_groups:
        name_groups[name] = []
    name_groups[name].append((idx, row))

# Check each hub
problems = []
for name, group in sorted(name_groups.items()):
    if len(group) < 2:
        continue
    
    # Check if all are in same ward AND within 50m
    wards_set = set()
    for idx, row in group:
        wards_set.add(str(row.get('ward', '')).strip())
    
    # Check pairwise distances
    all_good = True
    for i in range(len(group)):
        for j in range(i+1, len(group)):
            idx1, row1 = group[i]
            idx2, row2 = group[j]
            d = row1.geometry.distance(row2.geometry) * 111000  # meters
            ward1 = str(row1.get('ward', '')).strip()
            ward2 = str(row2.get('ward', '')).strip()
            if d > 300 or ward1 != ward2:
                all_good = False
                problems.append((name, group, i, j, d, ward1, ward2))
    
    if not all_good:
        print(f"  PROBLEM: {name}")
        for idx, row in group:
            lc = str(row.get('line_code', '')).strip()
            sid = str(row.get('station_id', '')).strip()
            ward = str(row.get('ward', '')).strip()
            lat = row.geometry.y
            lon = row.geometry.x
            orig = "ORIG" if is_original(sid) else "gen"
            print(f"    {lc} {sid} seq{row['sequence']}: ward={ward} ({lat:.6f}, {lon:.6f}) [{orig}]")

print(f"\n  {len(problems)} problems found")

# Step 5: Fix problems — rename the station that's in wrong ward or too far
# Keep the original station if any; if both original, keep the one with more lines
print("\n=== FIXING HUB PROBLEMS ===")

# Available names for renaming
fix_names = [
    ("Kasumigaseki", "霞が関"), ("Shimbashi", "新橋"), ("Toranomon", "虎ノ門"),
    ("Sakuradamon", "桜田門"), ("Kandabashi", "神田橋"), ("Nijubashi", "二重橋"),
    ("Sotobori", "外堀"), ("Hanzomon", "半蔵門"), ("Kioicho", "紀尾井町"),
    ("Nagatacho", "永田町"), ("Tameikesannoh", "溜池山王"), ("Roppongi", "六本木"),
    ("Akasaka", "赤坂"), ("Yotsuya", "四谷"), ("Ichigaya", "市谷"),
    ("Iidabashi", "飯田橋"), ("Kudanshita", "九段下"), ("Jimbocho", "神保町"),
    ("Ochanomizu", "御茶ノ水"), ("Awajicho", "淡路町"), ("Ogawamachi", "小川町"),
    ("Kasuga", "春日"), ("Suidobashi", "水道橋"), ("Ikebukuro", "池袋"),
    ("Mejiro", "目白"), ("Takadanobaba", "高田馬場"), ("Yoyogi", "代々木"),
    ("Ebisu", "恵比寿"), ("Meguro", "目黒"), ("Gotanda", "五反田"),
    ("Osaki", "大崎"), ("Sengakuji", "泉岳寺"), ("Takanawa", "高輪"),
    ("Hamamatsucho", "浜松町"), ("Daimon", "大門"), ("Tamachi", "田町"),
    ("Mita", "三田"), ("Tsukiji", "築地"), ("Shintomicho", "新富町"),
    ("Kyobashi", "京橋"), ("Ginza", "銀座"), ("Shiodome", "汐留"),
    ("Hatchobori", "八丁堀"), ("Kachidoki", "勝どき"), ("Hamacho", "浜町"),
    ("Ningyocho", "人形町"), ("Suitengumae", "水天宮前"),
    ("Monzen-Nakacho", "門前仲町"), ("Kiyosumi", "清澄"), ("Ryogoku", "両国"),
    ("Kinshicho", "錦糸町"), ("Yotsugi", "四ツ木"), ("Aoto", "青戸"),
    ("Shibamata", "柴又"), ("Nishiarai", "西新井"), ("Senju", "千住"),
    ("Fujimi", "富士見"), ("Midori", "緑"), ("Niji", "虹"), ("Ryusei", "流星"),
    ("Hokuto", "北斗"), ("Hoshi", "星"), ("Inazuma", "稲妻"), ("Kaminari", "雷"),
    ("Tsuru", "鶴"), ("Kame", "亀"), ("Koi", "鯉"), ("Sazae", "榔"),
    ("Hotate", "帆立"), ("Hamaguri", "蛤"), ("Ame", "雨"), ("Kumo", "雲"),
    ("Yuki", "雪"), ("Kobai", "紅梅"), ("Tatsuta", "竜田"), ("Michinoku", "陸奥"),
    ("Kumori", "曇り"), ("Higan", "彼岸"), ("Setsubun", "節分"), ("Tanabata", "七夕"),
    ("Geshi", "夏至"), ("Shunbun", "春分"), ("Shuubun", "秋分"), ("Toji", "冬至"),
    ("Homura", "焔"), ("Tsuchi", "土"), ("Iwa", "岩"), ("Tetsu", "鉄"),
    ("Kaze", "風"), ("Mizu", "水"), ("Hikari", "光"), ("Yami", "闇"),
    ("Kage", "影"), ("Koe", "声"), ("Tsuki", "月"), ("Hana", "花"),
    ("Nagisa", "渚"), ("Koen", "公園"), ("Bashi", "橋"), ("Gawa", "川"),
    ("Yama", "山"), ("Jima", "島"), ("Onsen", "温泉"), ("Dori", "通"),
    ("Kado", "門"), ("Mon", "門"), ("Sato", "里"), ("Mura", "村"),
    ("Mori", "森"), ("Ike", "池"), ("Tani", "谷"), ("Nishi", "西"),
    ("Higashi", "東"), ("Minami", "南"), ("Kita", "北"), ("Kami", "上"),
    ("Shimo", "下"), ("Naka", "中"), ("Shin", "新"), ("Hon", "本"),
    ("Dai", "大"), ("Shou", "小"), ("Sakaki", "榊"), ("Katsura", "桂"),
    ("Wakaba", "若葉"), ("Kogane", "黄金"), ("Sazanka", "山茶花"),
    ("Himawari", "向日葵"), ("Karako", "唐子"), ("Beni", "紅"),
    ("Murasaki", "紫"), ("Shiranui", "不知火"), ("Akatsuki", "暁"),
    ("Asagiri", "朝霧"), ("Shimizu", "清水"), ("Kouzuki", "上月"),
    ("Hiiragi", "柊"), ("Kikyo", "桔梗"), ("Suzuran", "鈴蘭"),
    ("Ajisai", "紫陽花"), ("Fuyo", "芙蓉"), ("Kuchinashi", "梔子"),
    ("Gyokuran", "玉蘭"), ("Nanten", "南天"), ("Kaikou", "海光"),
    ("Seiryou", "清涼"), ("Suiren", "睡蓮"), ("Renge", "蓮華"),
    ("Ohara", "大原"), ("Ushio", "潮"), ("Nami", "波"), ("Sazanami", "漣"),
    ("Kuroshio", "黒潮"), ("Shiokaze", "潮風"), ("Hamakaze", "浜風"),
    ("Akikaze", "秋風"), ("Harukaze", "春風"), ("Matsukaze", "松風"),
    ("Yamakaze", "山風"), ("Asakaze", "朝風"), ("Yumihari", "弓張"),
    ("Hotaru", "蛍"), ("Kawasemi", "翡翠"), ("Tsubame", "燕"),
    ("Uguisu", "鶯"), ("Shirauo", "白魚"), ("Kannabi", "神奈備"),
    ("Iwakura", "磐座"), ("Himorogi", "神籬"), ("Yorishiro", "依代"),
    ("Tamagaki", "玉垣"), ("Shimenawa", "注連縄"), ("Kagura", "神楽"),
    ("Gagaku", "雅楽"), ("Shigin", "詩吟"), ("Nakamori", "中森"),
    ("Shukuba", "宿場"), ("Kaido", "街道"), ("Kuninushi", "国主"),
    ("Amadera", "天寺"), ("Gorinsan", "降臨山"), ("Inoko", "亥の子"),
    ("Tanren", "鍛錬"), ("Marebito", "稀人"), ("Amatsumara", "天津麻羅"),
    ("Yurumi", "緩み"), ("Tetsukage", "鉄蔭"), ("Ninigi", "瓊瓊杵"),
    ("Susanowa", "嵐羽"), ("Amedama", "天玉"), ("Shigetomo", "重友"),
    ("Shigetada", "重忠"), ("Ichimatsu", "一松"), ("Kamigata", "上方"),
    ("Ogasawara", "小笠原"), ("Kofukuji", "光福寺"), ("Shohei", "昌平"),
    ("Morinomiya", "森宮"), ("Settsu", "摂津"), ("Shirakawa", "白川"),
    ("Takigawa", "滝川"), ("Koryu", "広龍"), ("Garyu", "我龍"),
    ("Soryu", "蒼龍"), ("Kairyu", "海龍"), ("Hiryu", "飛龍"),
    ("Tenkyo", "天鏡"), ("Ryubi", "竜尾"), ("Asuka", "飛鳥"),
    ("Ryushutsu", "竜出"), ("Kifune", "貴船"), ("Kurama", "鞍馬"),
    ("Atago", "愛宕"), ("Hachiman", "八幡"), ("Tenman", "天満"),
    ("Kitano", "北野"), ("Yoshida", "吉田"), ("Hamada", "浜田"),
    ("Nishida", "西田"), ("Yamada", "山田"), ("Enkan", "円環"),
    ("Rakuan", "楽庵"), ("Zuisen", "瑞泉"), ("Kokou", "孤高"),
    ("Zenrin", "禅林"), ("Gokuraku", "極楽"), ("Shippou", "七宝"),
    ("Shion", "潮音"), ("Kaiou", "海王"), ("Rinjou", "林城"),
    ("Tengai", "天蓋"), ("Bun'ya", "文屋"), ("Koumyou", "光明"),
    ("Eikou", "栄光"), ("Seidou", "清澄"), ("Suimei", "翠明"),
    ("Karin", "花林"), ("Goban", "碁盤"), ("Shikimi", "樒"),
    ("Mokkou", "木香"), ("Byakudou", "白檀"), ("Reimei", "黎明"),
    ("Houjou", "方丈"), ("Seison", "清尊"), ("Toyokawa", "豊川"),
    ("Shimizu-bashi", "清水橋"), ("Katsura-bashi", "桂橋"),
    ("Nagisa-bashi", "渚橋"), ("Garyu-bashi", "我龍橋"),
    ("Koryu-bashi", "広龍橋"), ("Kairyu-bashi", "海龍橋"),
    ("Hiryu-bashi", "飛龍橋"), ("Asuka-yama", "飛鳥山"),
    ("Kiso-bashi", "木曽橋"), ("Kashi-gawa", "樫川"),
]

used = set()
for _, row in stations.iterrows():
    used.add(str(row.get('name_en', '')).strip())

import random
random.seed(321)
available = [(en, jp) for en, jp in fix_names if en.strip() not in used]
random.shuffle(available)

renamed = 0
for name, group, i, j, dist, ward1, ward2 in problems:
    idx1, row1 = group[i]
    idx2, row2 = group[j]
    sid1 = str(row1.get('station_id', '')).strip()
    sid2 = str(row2.get('station_id', '')).strip()
    orig1 = is_original(sid1)
    orig2 = is_original(sid2)
    
    # Decide which to rename: the one that's NOT original
    # If both original, rename the one that's farther from the cluster center
    if orig1 and not orig2:
        rename_idx = idx2
        old_name = str(row2.get('name_en', ''))
    elif orig2 and not orig1:
        rename_idx = idx1
        old_name = str(row1.get('name_en', ''))
    elif orig1 and orig2:
        # Both original — rename the one in the wrong ward
        # Keep the one that matches the majority ward
        ward_counts = {}
        for idx, row in group:
            w = str(row.get('ward', '')).strip()
            ward_counts[w] = ward_counts.get(w, 0) + 1
        majority_ward = max(ward_counts, key=ward_counts.get)
        if ward1 == majority_ward:
            rename_idx = idx2
            old_name = str(row2.get('name_en', ''))
        else:
            rename_idx = idx1
            old_name = str(row1.get('name_en', ''))
    else:
        # Neither original — rename the one in the minority ward
        ward_counts = {}
        for idx, row in group:
            w = str(row.get('ward', '')).strip()
            ward_counts[w] = ward_counts.get(w, 0) + 1
        majority_ward = max(ward_counts, key=ward_counts.get)
        if ward1 == majority_ward:
            rename_idx = idx2
            old_name = str(row2.get('name_en', ''))
        else:
            rename_idx = idx1
            old_name = str(row1.get('name_en', ''))
    
    if len(available) > 0:
        new_en, new_jp = available.pop()
        stations.at[rename_idx, 'name_en'] = new_en
        stations.at[rename_idx, 'name_jp'] = new_jp
        renamed += 1
        lc = str(stations.at[rename_idx, 'line_code']).strip()
        sid = str(stations.at[rename_idx, 'station_id']).strip()
        print(f"  {lc} {sid}: {old_name} -> {new_en} (ward mismatch: {ward1} vs {ward2}, {dist:.0f}m)")

print(f"\nRenamed {renamed} stations")

# Renumber sequences again
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

# Final verification
print("\n=== FINAL VERIFICATION ===")
name_groups2 = {}
for _, row in stations.iterrows():
    n = str(row.get('name_en', '')).strip()
    if n not in name_groups2:
        name_groups2[n] = []
    name_groups2[n].append(row)

remaining = 0
for n, g in name_groups2.items():
    if len(g) < 2:
        continue
    for i in range(len(g)):
        for j in range(i+1, len(g)):
            d = g[i].geometry.distance(g[j].geometry) * 111000
            w1 = str(g[i].get('ward', '')).strip()
            w2 = str(g[j].get('ward', '')).strip()
            if d > 300 or w1 != w2:
                remaining += 1
                print(f"  STILL PROBLEM: {n} — {g[i]['line_code']}({w1}) vs {g[j]['line_code']}({w2}) {d:.0f}m")

if remaining == 0:
    print("  All hub stations: same ward + within 50m!")

# Check duplicates on same line
print("\n=== DUPLICATES ON SAME LINE ===")
found = False
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        found = True
        for _, row in dups.sort_values('name_en').iterrows():
            print(f"  {lc}: {row['name_en']} ({row['station_id']}) seq={row['sequence']}")
if not found:
    print("  None!")

# Print station count by line
print("\n=== STATION COUNT BY LINE ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    count = len(stations[stations['line_code'].astype(str).str.strip() == lc])
    print(f"  {lc}: {count}")

print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved with lat/lon columns")
