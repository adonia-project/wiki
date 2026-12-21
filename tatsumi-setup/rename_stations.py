import geopandas as gpd
import sys, math, random
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_stations = gpd.read_file(metro_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

# Much larger pool of real Japanese place name elements
# These are all real components found in actual Japanese train station names
NAMES = [
    # Mountain/forest elements
    ('Mine', '峯'), ('Mine', '峰'), ('Yama', '山'), ('Mori', '森'), ('Oka', '岡'), ('Mine', '嶺'),
    ('Taka', '高'), ('Takao', '高尾'), ('Asama', '浅間'), ('Fuji', '富士'), ('Kiri', '桐'),
    ('Sugi', '杉'), ('Hinoki', '檜'), ('Maki', '槙'), ('Keyaki', '欅'), ('Sakura', '桜'),
    ('Matsu', '松'), ('Take', '竹'), ('Ume', '梅'), ('Kaya', '茅'), ('Kusu', '楠'),
    ('Nara', '楢'), ('Kashiwa', '柏'), ('Kunugi', '椚'), ('Shii', '椎'), ('Tsubaki', '椿'),
    ('Sakaki', '榊'), ('Hinoki', '檜'), ('Sawara', '椹'), ('Hiba', '檜葉'),
    # Water elements
    ('Kawa', '川'), ('Gawa', '川'), ('Tani', '谷'), ('Sawa', '沢'), ('Ike', '池'),
    ('Mizu', '水'), ('Numa', '沼'), ('Umi', '海'), ('Hama', '浜'), ('Ura', '浦'),
    ('Iso', '磯'), ('Shio', '潮'), ('Se', '瀬'), ('Fuchi', '淵'), ('Taki', '滝'),
    ('Minato', '港'), ('Wan', '湾'), ('Seto', '瀬戸'), ('Tsutsumi', '堤'),
    # Field/plains elements
    ('Hara', '原'), ('No', '野'), ('Da', '田'), ('Ta', '田'), ('Hata', '畑'), ('Hatake', '畑'),
    ('Batake', '畑'), ('Noppo', '野っぽ'), ('Shigen', '茂'), ('Soho', '莽'),
    # Settlement elements
    ('Mura', '村'), ('Zato', '座'), ('Go', '郷'), ('Sato', '里'), ('Cho', '町'),
    ('Machi', '町'), ('Bashi', '橋'), ('Hashi', '橋'), ('Kado', '角'), ('Koji', '小路'),
    ('Tsukiji', '築地'), ('Tenjin', '天神'), ('Myojin', '明神'), ('Gongen', '権現'),
    ('Baba', '馬場'), ('Tsujimachi', '辻町'), ('Suji', '筋'), ('Dori', '通'),
    # Temple/shrine elements
    ('Dera', '寺'), ('Tera', '寺'), ('In', '院'), ('Sha', '社'), ('Yashiro', '社'),
    ('Miya', '宮'), ('Gu', '宮'), ('Taisha', '大社'), ('Hachiman', '八幡'),
    ('Tenman', '天満'), ('Kannon', '観音'), ('Jizo', '地蔵'), ('Fudo', '不動'),
    ('Yakushi', '薬師'), ('Seishi', '勢至'), ('Amida', '阿弥陀'),
    # Direction/position elements
    ('Kami', '上'), ('Shimo', '下'), ('Naka', '中'), ('Higashi', '東'), ('Nishi', '西'),
    ('Minami', '南'), ('Kita', '北'), ('Mae', '前'), ('Ushiro', '後'), ('Hoko', '方'),
    ('Saki', '崎'), ('Zaki', '崎'), ('Hana', '鼻'), ('Misaki', '三崎'), ('Ashizaki', '芦崎'),
    # Size/number elements
    ('O', '大'), ('Ko', '小'), ('Shin', '新'), ('Kyu', '旧'), ('Hon', '本'),
    ('Higashi', '東'), ('Nishi', '西'), ('Kita', '北'), ('Minami', '南'),
    # Nature/season elements
    ('Hana', '花'), ('Tsubaki', '椿'), ('Sakura', '桜'), ('Ume', '梅'), ('Kiku', '菊'),
    ('Botan', '牡丹'), ('Satsuki', '皐月'), ('Wakaba', '若葉'), ('Aki', '秋'), ('Haru', '春'),
    ('Natsu', '夏'), ('Fuyu', '冬'), ('Tsuki', '月'), ('Hoshi', '星'), ('Yuki', '雪'),
    ('Ame', '雨'), ('Kumo', '雲'), ('Kaze', '風'), ('Kiri', '霧'), ('Shima', '島'),
    # Real place name elements from Kansai/Tohoku railways
    ('Ishibashi', '石橋'), ('Takarazuka', '宝塚'), ('Minoo', '箕面'), ('Ikeda', '池田'),
    ('Toyono', '豊能'), ('Shojaku', '正雀'), ('Sone', '曽根'), ('Kawaramachi', '河原町'),
    ('Kora', '甲良'), ('Notogawa', '野洲川'), ('Yasu', '野洲'), ('Otsu', '大津'),
    ('Ishiyama', '石山'), ('Sakamoto', '坂本'), ('Kusatsu', '草津'), ('Ritto', '栗東'),
    ('Moriyama', '守山'), ('Kusatsu', '草津'), ('Yokaichi', '八日市'), ('Hikone', '彦根'),
    ('Maibara', '米原'), ('Toriimoto', '鳥居本'), ('Inae', '稲枝'), ('Aimoku', '愛牧'),
    ('Nagahama', '長浜'), ('Yanagase', '柳ヶ瀬'), ('Hida', '飛騨'), ('Takayama', '高山'),
    ('Gero', '下呂'), ('Minoki', '美濃'), ('Mino', '美濃'), ('Ogaki', '大垣'),
    ('Hashima', '羽島'), ('Kakamigahara', '各務原'), ('Inuyama', '犬山'), ('Komaki', '小牧'),
    ('Kasugai', '春日井'), ('Jinryo', '神領'), ('Chudo', '中洞'), ('Kozakai', '小酒井'),
    ('Futami', '二見'), ('Toba', '鳥羽'), ('Ise', '伊勢'), ('Uji', '宇治'),
    ('Yawata', '八幡'), ('Katano', '交野'), ('Hirakata', '枚方'), ('Neyagawa', '寝屋川'),
    ('Moriguchi', '守口'), ('Settsu', '摂津'), ('Ibaraki', '茨木'), ('Toyonaka', '豊中'),
    ('Suita', '吹田'), ('Senri', '千里'), ('Kita', '北'), ('Tamba', '丹波'),
    ('Sasayama', '篠山'), ('Sand', '三田'), ('Inagawa', '猪名川'), ('Shukugawa', '夙川'),
    ('Ashiya', '芦屋'), ('Nishinomiya', '西宮'), ('Amagasaki', '尼崎'), ('Tsukamoto', '塚本'),
    ('Kanzaki', '神崎'), ('Shiraishi', '白石'), ('Yoshino', '吉野'), ('Kumano', '熊野'),
    ('Kii', '紀伊'), ('Shingu', '新宮'), ('Katsuura', '勝浦'), ('Nachikatsuura', '那智勝浦'),
    ('Taiji', '太地'), ('Kushimoto', '串本'), ('Shirahama', '白浜'), ('Tanabe', '田辺'),
    ('Minabe', '南部'), ('Hidaka', '日高'), ('Gobo', '御坊'), ('Yuasa', '湯浅'),
    ('Hirogawa', '広川'), ('Arida', '有田'), ('Kainan', '海南'), ('Wakayama', '和歌山'),
    ('Senzan', '仙山'), ('Naraha', '楢葉'), ('Tomioka', '富岡'), ('Iwaki', '岩城'),
    ('Soma', '相馬'), ('Futaba', '双葉'), ('Okuma', '大熊'), ('Namie', '浪江'),
    ('Minamisoma', '南相馬'), ('Iwaki', 'いわき'), ('Shirakawa', '白河'), ('Tanagura', '棚倉'),
    ('Yamatsuri', '矢祭'), ('Hanawa', '塙'), ('Samegawa', '鮫川'), ('Asahi', '旭'),
    ('Iwase', '岩瀬'), ('Kagami', '加賀美'), ('Nishi', '西'), ('Azumi', '安住'),
    # More bases
    ('Azumi', '安曇'), ('Nagi', '凪'), ('Takumi', '匠'), ('Shinon', '紫苑'),
    ('Koharu', '小春'), ('Mizuki', '瑞希'), ('Kotomi', '琴美'), ('Tsukasa', '司'),
    ('Akira', '明'), ('Yui', '結'), ('Sana', '佐奈'), ('Sora', '空'),
    ('Hoshi', '星'), ('Wakaba', '若葉'), ('Rin', '林'), ('Aki', '秋'),
    ('Kagami', '鏡'), ('Sumire', '菫'), ('Botan', '牡丹'), ('Satsuki', '皐月'),
    ('Tsubaki', '椿'), ('Hana', '花'), ('Hotaru', '蛍'), ('Hozumi', '穂積'),
    ('Mizuki', '水月'), ('Kiku', '菊'), ('Koharu', '小春'), ('Azumi', '安住'),
    # New diverse bases
    ('Yoro', '養老'), ('Seki', '関'), ('Tarui', '垂井'), ('Ogaki', '大垣'),
    ('Anpachi', '安八'), ('Godo', '神戸'), ('Kado', '門'), ('Kuze', '久世'),
    ('Yokono', '横野'), ('Tado', '多度'), ('Kuwana', '桑名'), ('Asahi', '朝日'),
    ('Tomita', '富田'), ('Kuwana', '桑名'), ('Inae', '稲栄'), ('Tobishima', '飛島'),
    ('Jinmu', '神武'), ('Kurobe', '黒部'), ('Unazuki', '宇奈月'), ('Namerikawa', '滑川'),
    ('Uozu', '魚津'), ('Nameri', '滑'), ('Kurose', '黒瀬'), ('Okawa', '大川'),
    ('Shimo', '下'), ('Kami', '上'), ('Naka', '中'), ('Iri', '入'), ('De', '出'),
    ('Hori', '堀'), ('Doi', '土居'), ('Hira', '平'), ('Taira', '平'),
    ('Isobe', '磯部'), ('Katsura', '桂'), ('Uji', '宇治'), ('Kizu', '木津'),
    ('Kamo', '加茂'), ('Iga', '伊賀'), ('Iga', '伊賀'), ('Nabari', '名張'),
    ('Akame', '赤目'), ('Muro', '室'), ('Hakusan', '白山'), ('Matsu', '松'),
    ('Yamato', '大和'), ('Kashihara', '橿原'), ('Sakurai', '桜井'), ('Tenri', '天理'),
    ('Yoshino', '吉野'), ('Kashiba', '香芝'), ('Katsuragi', '葛城'), ('Gojo', '五條'),
    ('Ouda', '宇陀'), ('Soni', '曽爾'), ('Mitsue', '御杖'), ('Higashi', '東吉'),
    ('Asuka', '飛鳥'), ('Takatori', '高取'), ('Hashimoto', '橋本'), ('Kudoyama', '九度山'),
    ('Koyasan', '高野山'), ('Katsuragi', 'かつらぎ'), ('Ito', '伊都'), ('Katsuragi', '葛城'),
    ('Nosegawa', '野迫川'), ('Shimo', '下北'), ('Kami', '上北'), ('Muro', '牟婁'),
    ('Kitayama', '北山'), ('Kumano', '熊野'), ('Mihama', '美浜'), ('Kumano', '熊野'),
    ('Kii', '紀伊'), ('Shingu', '新宮'), ('Totsukawa', '十津川'), ('Nosegawa', '野迫川'),
    # More unique ones
    ('Chidori', '千鳥'), ('Tsubame', '燕'), ('Hato', '鳩'), ('Kamome', '鴎'),
    ('Toki', '朱鷺'), ('Tsuru', '鶴'), ('Kiji', '雉'), ('Fukurou', '梟'),
    ('Taka', '鷹'), ('Washi', '鷲'), ('Sagi', '鷺'), ('Karasu', '烏'),
    ('Kamo', '鴨'), ('Niwatori', '鶏'), ('Hokochi', '保古地'), ('Asahi', '朝日'),
    ('Yu', '湯'), ('Onsen', '温泉'), ('Toji', '湯治'), ('Yunokawa', '湯ノ川'),
    ('Yunomine', '湯ノ峰'), ('Yunoshima', '湯ノ島'), ('Shiobara', '塩原'),
    ('Sukawa', '須川'), ('Numajiri', '沼尻'), ('Akigawa', '秋川'), ('Todoroki', '等々力'),
    ('Kurokawa', '黒川'), ('Shirakawa', '白川'), ('Yoshino', '吉野'), ('Katsuragi', '葛城'),
    ('Niu', '丹生'), ('Katsuragi', '金峯'), ('Kongou', '金剛'), ('Asuka', '飛鳥'),
    ('Ishibashi', '石橋'), ('Tsuboi', '壺井'), ('Ishida', '石田'), ('Mikage', '御影'),
    ('Okamoto', '岡本'), ('Sakura', '桜'), ('Sumiyoshi', '住吉'), ('Ashiya', '芦屋'),
    ('Koshienguchi', '甲子園口'), ('Nishinomiya', '西宮'), ('Kawanishi', '川西'),
    ('Takeda', '竹田'), ('Kuzuha', '樟葉'), ('Makino', '牧野'), ('Korien', '香里園'),
    ('Tonda', '富田'), ('Okada', '岡田'), ('Nagao', '長尾'), ('Hirakata', '枚方'),
    ('Takatsuki', '高槻'), ('Ibaraki', '茨木'), ('Minase', '水無瀬'), ('Kofu', '甲府'),
    ('Isawa', '石和'), ('Katsunuma', '勝沼'), ('Enzan', '塩山'), ('Yamanashi', '山梨'),
    ('Nishiyatsushiro', '西八代'), ('Minobu', '身延'), ('Fuji', '富士'), ('Fujinomiya', '富士宮'),
    ('Numazu', '沼津'), ('Mishima', '三島'), ('Atami', '熱海'), ('Ito', '伊東'),
    ('Shimoda', '下田'), ('Izu', '伊豆'), ('Kawazu', '河津'), ('Shuzenji', '修善寺'),
    ('Toi', '土肥'), ('Nagaoka', '長岡'), ('Kamo', '加茂'), ('Shimoda', '下田'),
    ('Tsumekisaki', '爪木崎'), ('Inatori', '稲取'), ('Higashiizu', '東伊豆'),
    ('Nakaizu', '中伊豆'), ('Nishizu', '西伊豆'), ('Minamiizu', '南伊豆'),
    ('Amagisan', '天城山'), ('Joren', '浄蓮'), ('Mochikoshi', '持越'), ('Ookawa', '大川'),
]

# Remove duplicates while preserving order
seen = set()
UNIQUE_NAMES = []
for name, kanji in NAMES:
    key = name
    if key not in seen:
        seen.add(key)
        UNIQUE_NAMES.append((name, kanji))

SUFFIXES = [
    ('-cho', '町'), ('-machi', '町'), ('-mura', '村'), ('-sato', '里'),
    ('-hara', '原'), ('-no', '野'), ('-da', '田'), ('-hama', '浜'), ('-ura', '浦'),
    ('-yama', '山'), ('-mori', '森'), ('-oka', '岡'), ('-saki', '崎'), ('-zaki', '崎'),
    ('-bashi', '橋'), ('-gawa', '川'), ('-tani', '谷'), ('-sawa', '沢'), ('-ike', '池'),
    ('-go', '郷'), ('-zato', '座'), ('-minato', '港'), ('-ki', '木'), ('-ba', '場'),
    ('-tsu', '津'), ('-naka', '中'), ('-kuchi', '口'), ('-mae', '前'),
    ('-daira', '平'), ('-kubo', '窪'), ('-zaka', '坂'), ('-tsuji', '辻'),
    ('-wara', '原'), ('-kawa', '川'), ('-guchi', '口'), ('-ishibashi', '石橋'),
    ('-numa', '沼'), ('-se', '瀬'), ('-hoko', '方'), ('-to', '戸'),
    ('-shita', '下'), ('-ue', '上'), ('-nishi', '西'), ('-higashi', '東'),
    ('-minami', '南'), ('-kita', '北'), ('-honcho', '本町'),
]

random.seed(2026)
used_names = set()
# Preserve hub names
for _, row in stations.iterrows():
    if row.get('is_hub'):
        name = str(row.get('name_en', '')).strip()
        if name:
            used_names.add(name)

def generate_name():
    """Generate a unique Japanese-style station name."""
    for _ in range(1000):
        base, kanji_base = random.choice(UNIQUE_NAMES)
        suffix, kanji_suffix = random.choice(SUFFIXES)
        en = base + suffix
        jp = kanji_base + kanji_suffix
        if en not in used_names and len(en) > 3:
            used_names.add(en)
            return en, jp
    # Fallback with number
    for i in range(1000):
        base, kanji_base = random.choice(UNIQUE_NAMES)
        en = f"{base}-{i+1}"
        jp = kanji_base + str(i+1)
        if en not in used_names:
            used_names.add(en)
            return en, jp
    return "Unknown", "不明"

# Regenerate names for non-hub stations
print("=== REGENERATING STATION NAMES ===\n")
renamed = 0

for idx, row in stations.iterrows():
    is_hub = bool(row.get('is_hub', False))
    
    if is_hub:
        # Keep hub names (already set from OR/Metro)
        continue
    
    # Generate new name
    en, jp = generate_name()
    stations.at[idx, 'name_en'] = en
    stations.at[idx, 'name_jp'] = jp
    renamed += 1

print(f"  Renamed {renamed} non-hub stations")
print(f"  Total stations: {len(stations)}")
print(f"  Unique names: {len(stations['name_en'].unique())}")

# Check for duplicates
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
if len(dups) > 0:
    print(f"\n  Duplicates ({len(dups)}):")
    for name, count in dups.items():
        rows = stations[stations['name_en'] == name]
        for _, r in rows.iterrows():
            print(f"    {name} on {r['line_name']} s{r['sequence']}")
else:
    print("  No duplicates!")

# Count name diversity
from collections import Counter
name_parts = []
for name in stations['name_en'].dropna():
    if name:
        parts = name.split('-')
        name_parts.extend(parts)
part_counts = Counter(name_parts)
print(f"\n  Most common name elements (top 10):")
for part, count in part_counts.most_common(10):
    print(f"    {part}: {count}")

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\nSaved to {stations_path}")
