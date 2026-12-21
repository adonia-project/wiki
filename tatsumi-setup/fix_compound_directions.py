import geopandas as gpd
import sys, random
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

random.seed(77)

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Single-word name pool from Okaiken lore, nature, geography
# Format: (romaji, kanji)
name_pool = [
    # Nature / seasons
    ("Sakaki", "榊"), ("Tsukimi", "月見"), ("Hanami", "花見"), ("Asagiri", "朝霧"),
    ("Nagisa", "渚"), ("Shiomi", "潮見"), ("Arashiyama", "嵐山"), ("Katsura", "桂"),
    ("Komorebi", "木漏れ日"), ("Sazanka", "山茶花"), ("Himawari", "向日葵"),
    ("Karako", "唐子"), ("Wakaba", "若葉"), ("Kogane", "黄金"), ("Aogiri", "青桐"),
    ("Beni", "紅"), ("Murasaki", "紫"), ("Shiranui", "不知火"), ("Ranmaru", "蘭丸"),
    ("Kumori", "曇り"), ("Akatsuki", "暁"), ("Tatsuta", "竜田"), ("Michinoku", "陸奥"),
    # Mythology
    ("Kuninushi", "国主"), ("Amadera", "天寺"), ("Susanowa", "嵐羽"), ("Amedama", "天玉"),
    ("Ninigi", "瓊瓊杵"), ("Amatsumara", "天津麻羅"), ("Marebito", "稀人"),
    ("Gorinsan", "降臨山"), ("Yurumi", "緩み"), ("Tetsukage", "鉄蔭"),
    ("Inoko", "亥の子"), ("Tanren", "鍛錬"), ("Tesshin", "鉄身"), ("Nenja", "念者"),
    # History
    ("Shigetomo", "重友"), ("Shigetada", "重忠"), ("Terumasa", "輝将"),
    ("Ichimatsu", "一松"), ("Kamigata", "上方"), ("Ogasawara", "小笠原"),
    ("Takigawa", "滝川"), ("Shirakawa", "白川"), ("Kofukuji", "光福寺"),
    ("Shohei", "昌平"), ("Morinomiya", "森宮"), ("Settsu", "摂津"),
    # Geography
    ("Kiso", "木曽"), ("Kashi", "樫"), ("Koryu", "広龍"), ("Garyu", "我龍"),
    ("Soryu", "蒼龍"), ("Kairyu", "海龍"), ("Hiryu", "飛龍"), ("Tenkyo", "天鏡"),
    ("Mugishima", "麦島"), ("Nagashima", "長島"), ("Tamashima", "玉島"),
    ("Ryubi", "竜尾"), ("Asuka", "飛鳥"), ("Ryushutsu", "竜出"),
    ("Toyokawa", "豊川"), ("Shigenobu", "重信"), ("Kawauchi", "河内"),
    ("Karasaki", "唐崎"), ("Takahama", "高浜"), ("Habu", "生洲"),
    ("Ishite", "石手"), ("Tobe", "砥部"), ("Hojo", "北条"), ("Yodo", "淀"),
    ("Gomyo", "五明"), ("Asami", "浅海"), ("Takanoko", "高野子"),
    # Domain names
    ("Iwate", "岩手"), ("Fukushima", "福島"), ("Yamagata", "山形"),
    ("Yonezawa", "米沢"), ("Okazaki", "岡崎"), ("Ehime", "愛媛"),
    ("Gunma", "群馬"), ("Haruno", "春野"), ("Noto", "能登"),
    ("Shimabara", "島原"), ("Shiga", "滋賀"), ("Tachibana", "橘"),
    ("Tochigi", "栃木"), ("Suzuka", "鈴鹿"), ("Seto", "瀬戸"),
    ("Saitama", "埼玉"), ("Kitabara", "北原"), ("Mito", "水戸"),
    # Concepts
    ("Homura", "焔"), ("Tsuchi", "土"), ("Iwa", "岩"), ("Tetsu", "鉄"),
    ("Kaze", "風"), ("Mizu", "水"), ("Hikari", "光"), ("Yami", "闇"),
    ("Kage", "影"), ("Koe", "声"), ("Tsuki", "月"), ("Hana", "花"),
    ("Nagisa", "渚"), ("Koen", "公園"), ("Bashi", "橋"), ("Gawa", "川"),
    ("Yama", "山"), ("Jima", "島"), ("Onsen", "温泉"), ("Dori", "通"),
    # More evocative single-word names
    ("Reimei", "黎明"), ("Houjou", "方丈"), ("Kannabi", "神奈備"),
    ("Iwakura", "磐座"), ("Himorogi", "神籬"), ("Yorishiro", "依代"),
    ("Tamagaki", "玉垣"), ("Shimenawa", "注連縄"), ("Kagura", "神楽"),
    ("Gagaku", "雅楽"), ("Shigin", "詩吟"), ("Kado", "門"), ("Mon", "門"),
    ("Nakamori", "中森"), ("Shimizu", "清水"), ("Kouzuki", "上月"),
    ("Hiiragi", "柊"), ("Kikyo", "桔梗"), ("Suzuran", "鈴蘭"),
    ("Ajisai", "紫陽花"), ("Tsubaki", "椿"), ("Fuyo", "芙蓉"),
    ("Kuchinashi", "梔子"), ("Gyokuran", "玉蘭"), ("Nanten", "南天"),
    ("Kaikou", "海光"), ("Seiryou", "清涼"), ("Suiren", "睡蓮"),
    ("Renge", "蓮華"), ("Shukuba", "宿場"), ("Kaido", "街道"),
    ("Toji", "冬至"), ("Shunbun", "春分"), ("Shuubun", "秋分"),
    ("Geshi", "夏至"), ("Setsubun", "節分"), ("Tanabata", "七夕"),
    ("O-bon", "お盆"), ("Donto", "冬至"), ("Higan", "彼岸"),
    ("Ohara", "大原"), ("Ushio", "潮"), ("Nami", "波"), ("Sazanami", "漣"),
    ("Kuroshio", "黒潮"), ("Shiokaze", "潮風"), ("Hamakaze", "浜風"),
    ("Akikaze", "秋風"), ("Harukaze", "春風"), ("Kogarashi", "木枯らし"),
    ("Matsukaze", "松風"), ("Yamakaze", "山風"), ("Asakaze", "朝風"),
    ("Yumihari", "弓張"), ("Tsurigane", "吊鐘"), ("Kinsuta", "金鬢"),
    ("Uguisu", "鶯"), ("Hotaru", "蛍"), ("Kawasemi", "翡翠"),
    ("Tsubame", "燕"), ("Shirauo", "白魚"), ("Ayu", "鮎"),
    ("Katsuo", "鰹"), ("Tai", "鯛"), ("Suzuki", "鱸"),
    ("Kobai", "紅梅"), ("Enkan", "円環"), ("Rakuan", "楽庵"),
    ("Seison", "清尊"), ("Kokou", "孤高"), ("Zuisen", "瑞泉"),
    ("Kokou", "晃光"), ("Zenrin", "禅林"), ("Gokuraku", "極楽"),
    ("Shippou", "七宝"), ("Shion", "潮音"), ("Kaiou", "海王"),
    ("Rinjou", "林城"), ("Tengai", "天蓋"), ("Bun'ya", "文屋"),
    ("Koumyou", "光明"), ("Eikou", "栄光"), ("Seidou", "清澄"),
    ("Suimei", "翠明"), ("Karin", "花林"), ("Goban", "碁盤"),
    ("Shikimi", "樒"), ("Mokkou", "木香"), ("Byakudou", "白檀"),
    ("Kurama", "鞍馬"), ("Kifune", "貴船"), ("Atago", "愛宕"),
    ("Hachiman", "八幡"), ("Tenman", "天満"), ("Kitano", "北野"),
    ("Yoshida", "吉田"), ("Uchida", "内田"), ("Hamada", "浜田"),
    ("Nishida", "西田"), ("Yamada", "山田"), ("Mori", "森"),
    ("Ike", "池"), ("Tani", "谷"), ("Sato", "里"), ("Mura", "村"),
    ("Nishi", "西"), ("Higashi", "東"), ("Minami", "南"), ("Kita", "北"),
    ("Kami", "上"), ("Shimo", "下"), ("Naka", "中"), ("Shin", "新"),
    ("Hon", "本"), ("Kyu", "旧"), ("Dai", "大"), ("Shou", "小"),
]

# Get used names
used_en = set()
used_jp = set()
for _, row in stations.iterrows():
    used_en.add(str(row.get('name_en', '')))
    used_jp.add(str(row.get('name_jp', '')))

# Filter available names
available = [(en, jp) for en, jp in name_pool if en not in used_en and jp not in used_jp]
random.shuffle(available)

print(f"Available names: {len(available)}")

# For each line, get stations sorted by sequence
# Find compound names (XX-YY) and direction issues
changes = []

for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    if len(line_st) == 0:
        continue

    # Get the geographic extent of the line
    lats = [r.geometry.y for _, r in line_st.iterrows()]
    lons = [r.geometry.x for _, r in line_st.iterrows()]
    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)

    for seq_idx, (_, row) in enumerate(line_st.iterrows()):
        name_en = str(row.get('name_en', ''))
        name_jp = str(row.get('name_jp', ''))
        sid = str(row.get('station_id', ''))
        lat = row.geometry.y
        lon = row.geometry.x

        # Check if it's a compound name (XX-YY)
        is_compound = '-' in name_en and name_en.count('-') >= 1 and ' ' not in name_en.split('-')[0]

        # Check direction issues
        # Normalize position: 0 = first (one end), 1 = last (other end)
        if len(line_st) > 1:
            pos_frac = seq_idx / (len(line_st) - 1)
        else:
            pos_frac = 0.5

        # For lat-based directions: if line goes north-south
        lat_range = max_lat - min_lat
        lon_range = max_lon - min_lon

        has_direction_issue = False
        direction = None

        # Check Minami (south)
        if name_en.startswith('Minami-') or name_en.startswith('Minami '):
            direction = 'Minami'
            # Minami = south = should be in the southern part (lower lat = more negative)
            # In southern hemisphere, "south" = more negative lat
            if lat_range > 0.01:  # line has meaningful N-S extent
                lat_frac = (lat - min_lat) / lat_range if lat_range > 0 else 0.5
                if lat_frac < 0.3:  # station is in the north
                    has_direction_issue = True

        # Check Kita (north)
        if name_en.startswith('Kita-') or name_en.startswith('Kita '):
            direction = 'Kita'
            if lat_range > 0.01:
                lat_frac = (lat - min_lat) / lat_range if lat_range > 0 else 0.5
                if lat_frac > 0.7:  # station is in the south
                    has_direction_issue = True

        # Check Higashi (east)
        if name_en.startswith('Higashi-') or name_en.startswith('Higashi '):
            direction = 'Higashi'
            if lon_range > 0.01:
                lon_frac = (lon - min_lon) / lon_range if lon_range > 0 else 0.5
                if lon_frac < 0.3:  # station is in the west
                    has_direction_issue = True

        # Check Nishi (west)
        if name_en.startswith('Nishi-') or name_en.startswith('Nishi '):
            direction = 'Nishi'
            if lon_range > 0.01:
                lon_frac = (lon - min_lon) / lon_range if lon_range > 0 else 0.5
                if lon_frac > 0.7:  # station is in the east
                    has_direction_issue = True

        # Check Kami (upper/upstream)
        if name_en.startswith('Kami-') and lat_range > 0.01:
            direction = 'Kami'
            lat_frac = (lat - min_lat) / lat_range if lat_range > 0 else 0.5
            if lat_frac > 0.7:  # station is in the south (lower)
                has_direction_issue = True

        # Check Shimo (lower/downstream)
        if name_en.startswith('Shimo-') and lat_range > 0.01:
            direction = 'Shimo'
            lat_frac = (lat - min_lat) / lat_range if lat_range > 0 else 0.5
            if lat_frac < 0.3:  # station is in the north (upper)
                has_direction_issue = True

        # Replace if compound or direction issue
        if is_compound or has_direction_issue:
            if len(available) > 0:
                new_en, new_jp = available.pop()
                changes.append((row.name, sid, name_en, new_en, name_jp, new_jp, 'direction' if has_direction_issue else 'compound'))
            else:
                print(f"  OUT OF NAMES: {sid} {name_en}")

# Apply changes
for idx, sid, old_en, new_en, old_jp, new_jp, reason in changes:
    stations.at[idx, 'name_en'] = new_en
    stations.at[idx, 'name_jp'] = new_jp
    tag = ' [DIR]' if reason == 'direction' else ''
    print(f"  {sid}: {old_en} -> {new_en} ({new_jp}){tag}")

print(f"\nChanged {len(changes)} names ({len(available)} names remaining in pool)")

# Fix sequences
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

stations.to_file(path, driver='GPKG')
print(f"Saved {len(stations)} stations")
