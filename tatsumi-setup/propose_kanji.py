import json, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Build a lookup of all stations that HAVE kanji, by name_en
kanji_lookup = {}
all_stations = []

for code, stations in data['metro'].items():
    for s in stations:
        s['_system'] = 'Metro'; s['_line'] = f'Metro {code}'
        all_stations.append(s)
        if s.get('name_jp') and s['name_jp'] != 'None' and s['name_jp']:
            kanji_lookup[s['name_en']] = s['name_jp']
for name, ld in data['or'].items():
    for s in ld['stations']:
        s['_system'] = 'OR'; s['_line'] = name
        all_stations.append(s)
        if s.get('name_jp') and s['name_jp'] != 'None' and s['name_jp']:
            kanji_lookup[s['name_en']] = s['name_jp']
for name, ld in data['private'].items():
    for s in ld['stations']:
        s['_system'] = 'Private'; s['_line'] = name
        all_stations.append(s)
        if s.get('name_jp') and s['name_jp'] != 'None' and s['name_jp']:
            kanji_lookup[s['name_en']] = s['name_jp']

# Find all private stations with no kanji
missing = []
for s in all_stations:
    if s['_system'] != 'Private':
        continue
    jp = s.get('name_jp', '')
    if not jp or jp == 'None' or jp == '':
        missing.append(s)

# Proposed kanji for each station
# Category 1: Same name exists in another system with kanji
# Category 2: Real Japanese place name
# Category 3: Fictional name — propose based on romaji/patterns

proposed = {
    # === Same name exists with kanji in other systems ===
    'Aoi (Gakushuin-mae)': '葵（学習院前）',  # from Metro H/M
    'Hon-Karasaki': '本唐崎',  # from Metro D
    'Konishi': '小西',  # from Metro S
    'Nishi-Sugisawa': '西杉沢',  # from Metro M
    'Takanohara': '高ノ原',  # from Metro T
    'Sana-no': '佐奈野',  # from OR
    'Fukushima Airport': '福島空港',  # logical

    # === Real Japanese place names ===
    'Asahikawa': '旭川',
    'Atami': '熱海',
    'Atsugi': '厚木',
    'Hakata': '博多',
    'Hakusan': '白山',
    'Hamamatsu': '浜松',
    'Hisai': '久居',
    'Joetsu': '上越',
    'Joyo': '城陽',
    'Kamo': '加茂',
    'Kanda': '神田',
    'Kanegasaki': '金ヶ崎',
    'Kasama': '笠間',
    'Kawachinagano': '河内長野',
    'Narita': '成田',
    'Shirakawa': '白川',
    'Shizuoka': '静岡',
    'Soka': '草加',
    'Takarazuka': '宝塚',
    'Tokoname': '常滑',
    'Tsubame': '燕',
    'Ube': '宇部',
    'Uozu': '魚津',
    'Wajima': '輪島',
    'Yamanashi': '山梨',
    'Yamato': '大和',
    'Yao': '八尾',

    # === Fictional names — proposed kanji ===
    'Asago': '朝郷',
    'Dogo Honmachi': '道後本町',
    'Enoki-gawa': '榎川',
    'Fukuchi': '福地',
    'Gomyo': '御明',
    'Hongan-ji': '本願寺',
    'Ichiba': '市場',
    'Iwaida': '岩井田',
    'Kajiya Machi': '鍛冶屋町',
    'Kashiba': '香芝',
    'Kita Inoko-Machi': '北亥の子町',
    'Kita-Mihata': '北三方',
    'Matsubara Otemachi': '松原大手町',
    'Matsubaraguchi': '松原口',
    'Mihata': '三方',
    'Mihata Okaido': '三方御街道',
    'Nagashima Nichome': '長島二丁目',
    'Nakamura': '中村',
    'Naze': '奈瀬',
    'Nishi-Kanda': '西神田',
    'Nishi-Uonuma': '西魚沼',
    'Nogata': '野田',
    'OR Iwaida': '岡見岩井田',
    'Oya': '大谷',
    'Sadamatsu': '貞松',
    'Sakaemachi': '栄町',
    'Shingu': '新宮',
    'Tokuden-Nagashima': '徳電長島',
    'Toyohashi-ba': '豊橋場',
    'Uonumacho': '魚沼町',
    'Okami Chuo': '大紙中央',
}

# Print organized by line
by_line = defaultdict(list)
for s in missing:
    by_line[s['_line']].append(s)

print(f"Total missing kanji: {len(missing)}")
print(f"Proposed kanji for: {len(proposed)}")

for line_name in sorted(by_line.keys()):
    stations = by_line[line_name]
    print(f"\n{'='*60}")
    print(f"  {line_name} ({len(stations)} missing)")
    print(f"{'='*60}")
    for s in sorted(stations, key=lambda x: x.get('sequence', 0)):
        name = s['name_en']
        jp = proposed.get(name, '??? NEEDS KANJI')
        match = 'MATCHED' if name in proposed else '*** MISSING ***'
        print(f"  {s.get('sequence', '?'):3d}. {name:30s} → {jp:15s} {match}")

# Check if any are still missing
unmatched = [s['name_en'] for s in missing if s['name_en'] not in proposed]
if unmatched:
    print(f"\n\n*** STILL MISSING ({len(unmatched)}): ***")
    for name in unmatched:
        print(f"  {name}")
