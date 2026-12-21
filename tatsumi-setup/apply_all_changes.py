import sqlite3, json, sys, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# ============================================================
# Helper: determine if a name should keep its dash
# ============================================================
def should_keep_dash(name):
    if name.startswith('Hon-') or name.startswith('Shin-'):
        return True
    if 'Airport' in name:
        return True
    if 'Okami-' in name and 'Tobu' not in name:
        return True
    parts = name.split('-')
    if len(parts) == 2 and parts[0] in ['Higashi', 'Minami', 'Kita', 'Nishi']:
        return True
    if len(parts) >= 3:
        return True
    # Two distinct place names joined
    if name in ('Hozumi-Oiwake', 'Akitetsu-Tokai', 'Imaichi-Meimon',
                'Matsubara-Senri', 'Miyoshi-Nagashima'):
        return True
    # National Diet
    if 'National Diet' in name:
        return True
    # Names with spaces (compound): keep as-is
    if ' ' in name.strip() and '(' not in name:
        return True
    return False

def rename_no_dash(name):
    # Handle parenthetical suffixes like "Amadera-machi (H)"
    paren = ''
    m = re.search(r'\s*\((.+)\)$', name)
    if m:
        paren = ' (' + m.group(1) + ')'
        name = name[:m.start()].strip()
    
    new_name = name.replace('-', '').lower()
    new_name = new_name[0].upper() + new_name[1:]
    return new_name + paren

# ============================================================
# 1. OR DASH REDUCTION
# ============================================================
or_rename_map = {}
for line_name, ld in data['or'].items():
    for s in ld['stations']:
        name = s.get('name_en', '')
        if '-' not in name:
            continue
        if should_keep_dash(name):
            continue
        new_name = rename_no_dash(name)
        if new_name != name:
            or_rename_map[name] = new_name

or_path = f'{base}\\OR Railways\\OR Stations v5c.gpkg'
conn = sqlite3.connect(or_path)
cur = conn.cursor()
or_updated = 0
or_not_found = []
for old_name, new_name in sorted(or_rename_map.items()):
    cur.execute('SELECT COUNT(*) FROM "OR Stations" WHERE name_en = ?', (old_name,))
    count = cur.fetchone()[0]
    if count > 0:
        cur.execute('UPDATE "OR Stations" SET name_en = ? WHERE name_en = ?', (new_name, old_name))
        or_updated += cur.rowcount
    else:
        or_not_found.append(old_name)
conn.commit()
conn.close()

# ============================================================
# 2. METRO DASH REDUCTION
# ============================================================
metro_rename_map = {}
for code, stations in data['metro'].items():
    for s in stations:
        name = s.get('name_en', '')
        if '-' not in name:
            continue
        if should_keep_dash(name):
            continue
        new_name = rename_no_dash(name)
        if new_name != name:
            metro_rename_map[name] = new_name

# Check Metro station GeoPackage structure
metro_path = f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg'
conn = sqlite3.connect(metro_path)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
tables = [r[0] for r in cur.fetchall()]
metro_table = tables[0] if tables else None
cur.execute(f'PRAGMA table_info("{metro_table}")')
metro_cols = [r[1] for r in cur.fetchall()]
metro_updated = 0
metro_not_found = []
for old_name, new_name in sorted(metro_rename_map.items()):
    cur.execute(f'SELECT COUNT(*) FROM "{metro_table}" WHERE name_en = ?', (old_name,))
    count = cur.fetchone()[0]
    if count > 0:
        cur.execute(f'UPDATE "{metro_table}" SET name_en = ? WHERE name_en = ?', (new_name, old_name))
        metro_updated += cur.rowcount
    else:
        metro_not_found.append(old_name)
conn.commit()
conn.close()

# ============================================================
# 3. PRIVATE DASH REDUCTION
# ============================================================
priv_rename_map = {}
for line_name, ld in data['private'].items():
    for s in ld['stations']:
        name = s.get('name_en', '')
        if '-' not in name:
            continue
        if should_keep_dash(name):
            continue
        new_name = rename_no_dash(name)
        if new_name != name:
            priv_rename_map[name] = new_name

priv_path = f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
conn = sqlite3.connect(priv_path)
cur = conn.cursor()
priv_updated = 0
priv_not_found = []
for old_name, new_name in sorted(priv_rename_map.items()):
    cur.execute('SELECT COUNT(*) FROM "Private Railways Stations" WHERE name_en = ?', (old_name,))
    count = cur.fetchone()[0]
    if count > 0:
        cur.execute('UPDATE "Private Railways Stations" SET name_en = ? WHERE name_en = ?', (new_name, old_name))
        priv_updated += cur.rowcount
    else:
        priv_not_found.append(old_name)
conn.commit()
conn.close()

# ============================================================
# 4. PRIVATE KANJI ADDITION
# ============================================================
kanji_map = {
    'Aoi (Gakushuin-mae)': '葵（学習院前）', 'Hon-Karasaki': '本唐崎',
    'Konishi': '小西', 'Nishi-Sugisawa': '西杉沢', 'Takanohara': '高ノ原',
    'Sana-no': '佐奈野', 'Fukushima Airport': '福島空港',
    'Asahikawa': '旭川', 'Atami': '熱海', 'Atsugi': '厚木',
    'Hakata': '博多', 'Hakusan': '白山', 'Hamamatsu': '浜松',
    'Hisai': '久居', 'Joetsu': '上越', 'Joyo': '城陽',
    'Kamo': '加茂', 'Kanda': '神田', 'Kanegasaki': '金ヶ崎',
    'Kasama': '笠間', 'Kawachinagano': '河内長野', 'Narita': '成田',
    'Shirakawa': '白川', 'Shizuoka': '静岡', 'Soka': '草加',
    'Takarazuka': '宝塚', 'Tokoname': '常滑', 'Tsubame': '燕',
    'Ube': '宇部', 'Uozu': '魚津', 'Wajima': '輪島',
    'Yamanashi': '山梨', 'Yamato': '大和', 'Yao': '八尾',
    'Asago': '朝郷', 'Dogo Honmachi': '道後本町', 'Enoki-gawa': '榎川',
    'Fukuchi': '福地', 'Gomyo': '御明', 'Hongan-ji': '本願寺',
    'Ichiba': '市場', 'Iwaida': '岩井田', 'Kajiya Machi': '鍛冶屋町',
    'Kashiba': '香芝', 'Kita Inoko-Machi': '北亥の子町', 'Kita-Mihata': '北三方',
    'Matsubara Otemachi': '松原大手町', 'Matsubaraguchi': '松原口',
    'Mihata': '三方', 'Mihata Okaido': '三方御街道',
    'Nagashima Nichome': '長島二丁目', 'Nakamura': '中村', 'Naze': '奈瀬',
    'Nishi-Kanda': '西神田', 'Nishi-Uonuma': '西魚沼', 'Nogata': '野田',
    'OR Iwaida': '大紙岩井田', 'Oya': '大谷', 'Sadamatsu': '貞松',
    'Sakaemachi': '栄町', 'Shingu': '新宮', 'Tokuden-Nagashima': '徳電長島',
    'Toyohashi-ba': '豊橋場', 'Uonumacho': '魚沼町', 'Okami Chuo': '大紙中央',
}

conn = sqlite3.connect(priv_path)
cur = conn.cursor()
kanji_updated = 0
kanji_not_found = []
kanji_already = []
for name_en, proposed_kanji in sorted(kanji_map.items()):
    cur.execute('SELECT fid, name_jp FROM "Private Railways Stations" WHERE name_en = ?', (name_en,))
    rows = cur.fetchall()
    if not rows:
        kanji_not_found.append(name_en)
        continue
    for fid, current_jp in rows:
        if current_jp and current_jp != 'None' and current_jp != '':
            kanji_already.append((name_en, current_jp))
            continue
        cur.execute('UPDATE "Private Railways Stations" SET name_jp = ? WHERE fid = ?', (proposed_kanji, fid))
        kanji_updated += cur.rowcount
conn.commit()
conn.close()

# ============================================================
# 5. PRINT RESULTS
# ============================================================
print(f"{'='*60}")
print(f"RESULTS SUMMARY")
print(f"{'='*60}")
print(f"OR stations renamed:          {or_updated}")
print(f"Metro stations renamed:       {metro_updated}")
print(f"Private stations renamed:     {priv_updated}")
print(f"Private kanji added:          {kanji_updated}")
print(f"Total changes:                {or_updated + metro_updated + priv_updated + kanji_updated}")

print(f"\n{'='*60}")
print(f"OR RENAMES ({or_updated})")
print(f"{'='*60}")
for old, new in sorted(or_rename_map.items()):
    print(f"  {old:40s} → {new}")

print(f"\n{'='*60}")
print(f"METRO RENAMES ({metro_updated})")
print(f"{'='*60}")
for old, new in sorted(metro_rename_map.items()):
    print(f"  {old:40s} → {new}")

print(f"\n{'='*60}")
print(f"PRIVATE RENAMES ({priv_updated})")
print(f"{'='*60}")
for old, new in sorted(priv_rename_map.items()):
    print(f"  {old:40s} → {new}")

print(f"\n{'='*60}")
print(f"PRIVATE KANJI ADDED ({kanji_updated})")
print(f"{'='*60}")
for name_en, kanji in sorted(kanji_map.items()):
    print(f"  {name_en:30s} → {kanji}")

if or_not_found:
    print(f"\nOR NOT FOUND ({len(or_not_found)}): {or_not_found}")
if metro_not_found:
    print(f"\nMETRO NOT FOUND ({len(metro_not_found)}): {metro_not_found}")
if priv_not_found:
    print(f"\nPRIVATE NOT FOUND ({len(priv_not_found)}): {priv_not_found}")
if kanji_not_found:
    print(f"\nKANJI NOT FOUND ({len(kanji_not_found)}): {kanji_not_found}")
if kanji_already:
    print(f"\nKANJI ALREADY EXIST ({len(kanji_already)}):")
    for n, jp in kanji_already:
        print(f"  {n}: {jp}")
