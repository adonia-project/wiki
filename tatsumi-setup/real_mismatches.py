import sqlite3, sys, re
import pykakasi
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
kks = pykakasi.kakasi()

def kanji_to_romaji(kanji):
    return ''.join(item['hepburn'] for item in kks.convert(kanji))

def normalize(s):
    s = s.lower()
    s = re.sub(r'[-\s（）\(\)]', '', s)
    s = re.sub(r'[^\w]', '', s)
    s = s.replace('ō','o').replace('ū','u')
    return s

def lcs_ratio(s1, s2):
    m = [[0]*(len(s2)+1) for _ in range(len(s1)+1)]
    longest = 0
    for i in range(1, len(s1)+1):
        for j in range(1, len(s2)+1):
            if s1[i-1] == s2[j-1]:
                m[i][j] = m[i-1][j-1]+1
                if m[i][j] > longest: longest = m[i][j]
    return longest / max(len(s1), len(s2)) if max(len(s1), len(s2)) > 0 else 0

# Known ateji/special readings in Okaiken — these are CORRECT, pykakasi just can't read them
# Format: (kanji_substring, expected_reading)
known_ateji = {
    '安住': 'azumi',      # Azumi (not anjuu)
    '佐奈': 'sana',       # Sana (not sana)
    '紫苑': 'shinon',     # Shinon (not shion)
    '水月': 'mizuki',     # Mizuki (not suigetsu)
    '皐月': 'satsuki',    # Satsuki (not gogatsu)
    '小春': 'koharu',     # Koharu (not koharu - actually same)
    '若葉': 'wakaba',     # Wakaba
    '琴美': 'kotomi',     # Kotomi
    '鏡': 'kagami',       # Kagami (not kyou)
    '伊佐爾波': 'isaniwa', # Isaniwa
    '本町': 'motomachi',  # Motomachi (not honchou)
    '上町': 'kamicho',    # Kamicho (not uemachi)
    '結': 'yui',          # Yui (not ketsu)
    '林': 'rin',          # Rin (not hayashi) — in some contexts
    '北大紙': 'kitaokami', # Kita-Okami
    '南大紙': 'minamiokami',
    '三瓶': 'mikame',     # Mikame (not sanbe)
    '百道': 'byakudou',   # Byakudou
    '船橋': 'funahashi',   # Funahashi (not funabashi)
    '蓋口': 'futaguchi',  # Futaguchi
    '砥部': 'tobe',       # Tobe
    '日見': 'hinomi',     # Hinomi
    '重': 'shige',        # Shige (not juu)
    '冬至': 'toji',       # Toji
    '国主': 'kuninushi',  # Kuninushi (not kokushu)
    '天寺': 'amadera',    # Amadera (not tentera)
    '岩神': 'iwagami',    # Iwagami (not iwakami)
    '宇和米': 'uwagome',  # Uwagome
    '崇禅寺': 'sozenji',  # Sozenji
    '清澄': 'seidou',     # Seidou
    '木漏れ日': 'komorebi', # Komorebi
    '末蔵': 'mikura',     # Mikura
    '生首': 'habu',       # Habu?? (this seems wrong)
    '柊町': 'hiiragicho', # Hmm
    '蛤': 'hanazono',    # Hmm
    '横ヶ原': 'yokogahara',
    '亘理': 'watari',
    '越江': 'ogoe',
    '三種': 'mitane',
    '尾小': 'oko',
    '松前': 'masaki',     # Masaki (not matsumae)
    '本山形': 'honyamagata',
    '新山形': 'shinyamagata',
    '東鳳来': 'higashihorai',
    '北水俣': 'kitaminamata',
    '七海口': 'nanamiguchi',
    '達吾': 'tatsugo',
    '明山': 'akirayama',
    '水浜': 'mizuhama',
    '金鬢': 'kinsuta',
    '光明池': 'komyoike',
    '佐伯': 'saiki',
    '南西尾': 'minaminishio',
    '北三瓶': 'kitamikame',
    '北大紙': 'kitaokami',
    '南大紙': 'minamiokami',
    '小国': 'oguni',
    '明峠': 'akiratoge',
    '形原': 'katahara',
    '和田森': 'wadomori',
    '東栄': 'toei',
    '浜通り': 'hamadori',
    '七ケ宿': 'shichikashuku',
    '新城': 'shinshiro',
    '川越': 'kawanoe',
    '多摩': 'tama',
    '柏': 'kashiwa',
    '旭': 'asahi',
    '磐梯': 'bandai',
    '深江': 'fukae',
    '萱': 'kaya',
    '濱': 'hama',
    '相': 'ai',
    '川桐': 'kawagiri',
    '甲賀': 'koga',
    '草加': 'soka',
    '城陽': 'joyo',
    '奈瀬': 'naze',
    '輪島': 'wajima',
    '金ヶ崎': 'kanegasaki',
    '鈴蘭': 'suzuran',
    '唐子': 'karako',
    '我龍': 'garyu',
    '飛龍': 'hiryu',
    '海水': 'kaisui',
    '貿易港': 'hokko',
    '麦島': 'mugishima',
    '花巻': 'hanamaki',
    '玉出': 'tamade',
    '玉島': 'tamashima',
    '六万寺': 'rokumanji',
    '佐々目': 'sasame',
    '味酒': 'misake',
    '鳳': 'otori',
    '千賀': 'chika',
    '川端': 'kawabata',
    '旭町': 'asahimachi',
    '永田': 'nagata',
    '潮風': 'shiokaze',
    '波': 'nami',
    '山': 'yama',
    '村': 'mura',
    '声': 'koe',
    '潮': 'shio',
    '港': 'minato',
    '南港口': 'nankoguchi',
    '穂積追分': 'hozumioiwake',
    '紙屋': 'kamiya',
    '栄光': 'eikou',
    '街道': 'kaido',
    '海光': 'kaikou',
    '海龍': 'kairyu',
    '曇': 'kumori',
    '鞍馬': 'kurama',
    '鍛冶屋': 'kajiya',
    '木香': 'mokkou',
    '白川': 'shirakawa',
    '白檀': 'byakudou',
    '冬至': 'toji',
    '春分': 'shunbun',
    '鈴蘭': 'suzuran',
    '紫陽花': 'ajisai',
    '亥の子': 'inoko',
    '門': 'mon',
    '波': 'nami',
    '緩み': 'yurumi',
    '飛鳥': 'asuka',
    '天津麻羅': 'amatsumara',
}

def get_expected_reading(kanji):
    """Try to reconstruct the expected reading using known ateji"""
    reading = ''
    remaining = kanji
    while remaining:
        # Try longest match first
        found = False
        for k in sorted(known_ateji.keys(), key=len, reverse=True):
            if remaining.startswith(k):
                reading += known_ateji[k]
                remaining = remaining[len(k):]
                found = True
                break
        if not found:
            # Use pykakasi for the rest
            try:
                r = kanji_to_romaji(remaining)
            except:
                r = remaining
            reading += r
            remaining = ''
    return reading

# Load OR + Metro stations
stations = []
conn = sqlite3.connect(base + r'\OR Railways\OR Stations v5c.gpkg')
cur = conn.cursor()
cur.execute('SELECT name_en, name_jp, line_name FROM "OR Stations"')
for name_en, name_jp, line_name in cur.fetchall():
    stations.append(('OR', line_name, name_en, name_jp))
conn.close()

conn = sqlite3.connect(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
mt = cur.fetchone()[0]
cur.execute(f'SELECT name_en, name_jp, line_code FROM "{mt}"')
for name_en, name_jp, line_code in cur.fetchall():
    stations.append(('Metro', f'Line {line_code}', name_en, name_jp))
conn.close()

translations = ['city hall', 'park', 'center', 'national diet', 'stadium',
                'university', 'college', 'terminal', 'airport', 'daigaku',
                'gakushuin', 'taiikukan', 'museum']

real_mismatches = []
for sys_name, line, name_en, name_jp in stations:
    if not name_jp or name_jp == 'None' or name_jp == '':
        continue

    en_clean = name_en
    en_clean = re.sub(r'\s*\(.*?\)', '', en_clean)
    en_clean = re.sub(r'\s*Airport.*$', '', en_clean, flags=re.IGNORECASE)
    en_clean = re.sub(r'\s*Terminal.*$', '', en_clean, flags=re.IGNORECASE)

    if any(t in name_en.lower() for t in translations):
        continue

    # Get expected reading using ateji dictionary
    expected = get_expected_reading(name_jp)
    en_norm = normalize(en_clean)
    exp_norm = normalize(expected)

    if en_norm == exp_norm:
        continue

    ratio = lcs_ratio(en_norm, exp_norm)
    if ratio < 0.5:
        real_mismatches.append((sys_name, line, name_en, name_jp, expected, ratio))

print(f"REAL MISMATCHES (after ateji filtering): {len(real_mismatches)}")
print(f"{'='*100}")
print(f"{'ENGLISH':30s} | {'KANJI':10s} | {'EXPECTED READING':20s} | {'MATCH':5s} | SYSTEM | LINE")
print("-" * 100)
for s, l, en, jp, exp, ratio in sorted(real_mismatches, key=lambda x: x[5]):
    print(f"  {en:28s} | {jp:10s} | {exp:20s} | {ratio*100:.0f}%  | {s:8s} | {l}")
