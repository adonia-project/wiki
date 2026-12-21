import sqlite3, json, sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# ============================================================
# 1. OR DASH REDUCTION — update name_en in OR Stations v5c.gpkg
# ============================================================

# Build rename map: old_name -> new_name
keep_dash = {
    'Akitetsu-Tokai', 'Higashi-Horai', 'Higashi-Kawanoe', 'Higashi-Okazaki',
    'Hon-Sugisawa', 'Hon-Yamagata', 'Hozumi-Oiwake', 'Imaichi-Meimon',
    'Kita-Akita', 'Kita-Goshiki', 'Kita-Kasarizaki', 'Kita-Koniya',
    'Kita-Mikame', 'Kita-Minamata', 'Kita-Misaki', 'Kita-Okami',
    'Minami-Asuke', 'Minami-Gamagori', 'Minami-Horai', 'Minami-Kudamatsu',
    'Minami-Kume', 'Minami-Niihema', 'Minami-Nishio', 'Minami-Takanoko',
    'Minami-Tomioka', 'Minami-Toyohama', 'Minami-Yanai',
    'Nishi-Gunchu', 'Nishi-Ishite', 'Nishi-Iyo', 'Nishi-Kamiya',
    'Nishi-Mitsu-Minato', 'Okami-Tobe', 'Okami-Tobu Airport',
    'Okami-Yamagata', 'Shin-Yamagata',
}

# Load the JSON to get the full list of OR dashed stations
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

rename_map = {}  # old_name -> new_name
for line_name, ld in data['or'].items():
    for s in ld['stations']:
        name = s.get('name_en', '')
        if '-' not in name:
            continue
        if name in keep_dash:
            continue
        # Remove dash, lowercase, capitalize first letter
        new_name = name.replace('-', '').lower()
        new_name = new_name[0].upper() + new_name[1:]
        rename_map[name] = new_name

print(f"OR rename map: {len(rename_map)} stations")

# Apply to OR Stations v5c.gpkg
or_path = f'{base}\\OR Railways\\OR Stations v5c.gpkg'
conn = sqlite3.connect(or_path)
cur = conn.cursor()

or_updated = 0
or_not_found = []
for old_name, new_name in sorted(rename_map.items()):
    # Check if old_name exists
    cur.execute('SELECT COUNT(*) FROM "OR Stations" WHERE name_en = ?', (old_name,))
    count = cur.fetchone()[0]
    if count > 0:
        cur.execute('UPDATE "OR Stations" SET name_en = ? WHERE name_en = ?', (new_name, old_name))
        or_updated += cur.rowcount
    else:
        or_not_found.append(old_name)

conn.commit()
conn.close()
print(f"OR stations updated: {or_updated}")
if or_not_found:
    print(f"OR stations not found in GeoPackage ({len(or_not_found)}):")
    for n in or_not_found:
        print(f"  {n}")

# ============================================================
# 2. PRIVATE KANJI — update name_jp in Private Railways Stations
# ============================================================

# Proposed kanji map
kanji_map = {
    'Aoi (Gakushuin-mae)': '葵（学習院前）',
    'Hon-Karasaki': '本唐崎',
    'Konishi': '小西',
    'Nishi-Sugisawa': '西杉沢',
    'Takanohara': '高ノ原',
    'Sana-no': '佐奈野',
    'Fukushima Airport': '福島空港',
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
    'OR Iwaida': '大紙岩井田',
    'Oya': '大谷',
    'Sadamatsu': '貞松',
    'Sakaemachi': '栄町',
    'Shingu': '新宮',
    'Tokuden-Nagashima': '徳電長島',
    'Toyohashi-ba': '豊橋場',
    'Uonumacho': '魚沼町',
    'Okami Chuo': '大紙中央',
}

print(f"\nPrivate kanji map: {len(kanji_map)} stations")

# Apply to Private Railways Stations
priv_path = f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
conn = sqlite3.connect(priv_path)
cur = conn.cursor()

priv_updated = 0
priv_not_found = []
priv_already_has = []

for name_en, proposed_kanji in sorted(kanji_map.items()):
    # Check if station exists and has no kanji
    cur.execute('SELECT fid, name_jp FROM "Private Railways Stations" WHERE name_en = ?', (name_en,))
    rows = cur.fetchall()
    if not rows:
        priv_not_found.append(name_en)
        continue
    for fid, current_jp in rows:
        if current_jp and current_jp != 'None' and current_jp != '':
            priv_already_has.append((name_en, current_jp))
            continue
        cur.execute('UPDATE "Private Railways Stations" SET name_jp = ? WHERE fid = ?', (proposed_kanji, fid))
        priv_updated += cur.rowcount

conn.commit()
conn.close()
print(f"Private stations updated: {priv_updated}")
if priv_not_found:
    print(f"Private stations not found ({len(priv_not_found)}):")
    for n in priv_not_found:
        print(f"  {n}")
if priv_already_has:
    print(f"Private stations that already had kanji ({len(priv_already_has)}):")
    for n, jp in priv_already_has:
        print(f"  {n} → {jp}")

# ============================================================
# 3. PRINT RESULTS
# ============================================================

print(f"\n{'='*60}")
print(f"RESULTS SUMMARY")
print(f"{'='*60}")
print(f"OR stations renamed (dash removed): {or_updated}")
print(f"Private stations kanji added: {priv_updated}")
print(f"Total changes: {or_updated + priv_updated}")

# Print all OR renames
print(f"\n--- OR RENAMES ({or_updated}) ---")
for old_name, new_name in sorted(rename_map.items()):
    print(f"  {old_name:35s} → {new_name}")

# Print all private kanji additions
print(f"\n--- PRIVATE KANJI ADDED ({priv_updated}) ---")
for name_en, kanji in sorted(kanji_map.items()):
    print(f"  {name_en:30s} → {kanji}")
