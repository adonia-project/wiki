import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# ============================================
# 1. FIX IROHA + REVERT SAKI + CHECK LINE H
# ============================================
metro_path = base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_table = '00_OKAMI METRO STATIOND'

conn = sqlite3.connect(metro_path)
cur = conn.cursor()

# Fix Iroha: 彩華 → いろは (A10 and D15)
for code, seq in [('A', 10), ('D', 15)]:
    cur.execute(f'SELECT name_en, name_jp FROM "{metro_table}" WHERE line_code = ? AND sequence = ?', (code, seq))
    row = cur.fetchone()
    if row:
        cur.execute(f'UPDATE "{metro_table}" SET name_jp = ? WHERE line_code = ? AND sequence = ?', ('いろは', code, seq))
        print(f"  Iroha {code}{seq:02d}: {row[0]} | {row[1]} → いろは")

# Revert Saki: 崎 → 左記 (B08)
cur.execute(f'SELECT name_en, name_jp FROM "{metro_table}" WHERE line_code = ? AND sequence = ?', ('B', 8))
row = cur.fetchone()
if row:
    cur.execute(f'UPDATE "{metro_table}" SET name_jp = ? WHERE line_code = ? AND sequence = ?', ('左記', 'B', 8))
    print(f"  Saki B08: {row[0]} | {row[1]} → 左記 (reverted)")

# Check Line H sequencing from 21 to 24
print("\n=== LINE H SEQUENCES 20-26 ===")
cur.execute(f'SELECT sequence, name_en, name_jp FROM "{metro_table}" WHERE line_code = ? AND sequence >= 20 AND sequence <= 27 ORDER BY sequence', ('H',))
for seq, name_en, name_jp in cur.fetchall():
    print(f"  H{seq:>3.0f}: {name_en:<40s} | {name_jp}")

# Also check if Hiiragi-cho exists on Line H and what sequence it's at
print("\n=== LINE H: searching for Hiiragi-cho ===")
cur.execute(f'SELECT sequence, name_en, name_jp FROM "{metro_table}" WHERE line_code = ? AND name_en LIKE ?', ('H', '%Hiiragi%'))
for seq, name_en, name_jp in cur.fetchall():
    print(f"  H{seq:>3.0f}: {name_en:<40s} | {name_jp}")

# Fix Hiiragi-cho on H if found
cur.execute(f'SELECT sequence, name_en, name_jp FROM "{metro_table}" WHERE line_code = ? AND name_en LIKE ?', ('H', '%Hiiragi%'))
row = cur.fetchone()
if row:
    cur.execute(f'UPDATE "{metro_table}" SET name_jp = ? WHERE line_code = ? AND sequence = ?', ('柊町', 'H', row[0]))
    print(f"  Fixed: H{row[0]:>3.0f} {row[1]} | {row[2]} → 柊町")

conn.commit()
conn.close()

# ============================================
# 2. ADD KANJI TO STATIONS WITH NONE
# ============================================

# Metro stations with no kanji (none expected based on audit — none found in Metro)
# All "no kanji" stations are in OR and Private

# OR fixes
or_path = base + r'\OR Railways\OR Stations v5c.gpkg'
or_table = 'OR Stations'

or_kanji_fixes = {
    'OR Fukushima Airport Line': {
        'Fukushima Airport': '福島空港',
    },
    'OR Tokuyama Line North Connector': {
        'Tedori Meimon': '手取名門',
    },
}

# Private fixes — match by name_en since many have NULL sequence
priv_path = base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'

# Get the actual table name
conn = sqlite3.connect(priv_path)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%Private%' OR name LIKE '%Railway%'")
tables = [r[0] for r in cur.fetchall()]
print(f"\nPrivate Railway tables: {tables}")
priv_table = tables[0] if tables else 'Private Railways Stations'
conn.close()

# Comprehensive kanji mapping for stations with NULL name_jp
# Using standard Japanese kanji for each name
priv_kanji = {
    # Akitetsu Akita Line
    'Dogo Honmachi': '道後本町',
    'Atami': '熱海',
    # Akitetsu Asahi Line Connector
    'Enoki-gawa': '榎川',
    # Fukuden Fukushima Airport Line
    'Fukushima Airport': '福島空港',
    'Yao': '八尾',
    # Gomyo Railway Dogo Line (all 14)
    'Fukuchi': '福地',
    'Hamamatsu': '浜松',
    'Kanegasaki': '金ヶ崎',
    'Kashiba': '香芝',
    'Oya': '大谷',
    'Takarazuka': '宝塚',
    'Asahikawa': '旭川',
    'Shizuoka': '静岡',
    'Joyo': '城陽',
    'Yamato': '大和',
    'Tsubame': '燕',
    'Yamanashi': '山梨',
    'Shingu': '新宮',
    'Gomyo': '五明',
    # Gomyo Railway Gomyo Line (all 6)
    'Naze': '奈瀬',
    'Sana-no': '佐奈野',
    'Kasama': '笠間',
    'Takanohara': '高ノ原',
    'Nogata': '直方',
    # Matsubara Electric Railway
    'Mihata': '三旗',
    'Iwaida': '岩井田',
    'Konishi': '小西',
    'OR Iwaida': '岩井田',
    'Hakata': '博多',
    'Tokoname': '常滑',
    'Wajima': '輪島',
    'Sadamatsu': '定松',
    'Shirakawa': '白川',
    'Nakamura': '中村',
    'Atsugi': '厚木',
    # Matsubara Electric Railway Senri Line
    'Okami Chuo': '大紙中央',
    'Matsubara Otemachi': '松原大手町',
    'Aoi (Gakushuin-mae)': '葵 (学習院前)',
    'Sakaemachi': '栄町',
    'Matsubaraguchi': '松原口',
    'Narita': '成田',
    # Sugitetsu Main Line (all 22)
    'Hon-Karasaki': '本唐崎',
    'Soka': '草加',
    'Hakusan': '白山',
    'Asago': '朝来',
    'Nishi-Sugisawa': '西杉沢',
    'Ube': '宇部',
    'Kawachinagano': '河内長野',
    'Kita-Mihata': '北三旗',
    'Mihata Okaido': '三旗大街道',
    'Nishi-Kanda': '西神田',
    'Kanda': '神田',
    'Kamo': '加茂',
    'Joetsu': '上越',
    'Hisai': '久居',
    'Uozu': '魚津',
    'Kajiya Machi': '鍛冶屋町',
    'Hongan-ji': '本願寺',
    'Nishi-Uonuma': '西魚沼',
    'Uonumacho': '魚沼町',
    'Ichiba': '市場',
    'Toyohashi-ba': '豊橋場',
    # Tokuden Sakae Line
    'Kita Inoko-Machi': '北亥の子町',
    'Tokuden-Nagashima': '徳電長島',
    'Nagashima Nichome': '長島二丁目',
}

# Fix OR stations with no kanji
print("\n=== FIXING OR STATIONS WITH NO KANJI ===")
conn = sqlite3.connect(or_path)
cur = conn.cursor()
or_fixed = 0
for line_name, station_fixes in or_kanji_fixes.items():
    for name_en, correct_jp in station_fixes.items():
        cur.execute(f'SELECT name_en, name_jp FROM "{or_table}" WHERE line_name = ? AND name_en = ?', (line_name, name_en))
        row = cur.fetchone()
        if row:
            cur.execute(f'UPDATE "{or_table}" SET name_jp = ? WHERE line_name = ? AND name_en = ?', (correct_jp, line_name, name_en))
            print(f"  OR {line_name}: {name_en} | None → {correct_jp}")
            or_fixed += 1
conn.commit()
conn.close()
print(f"  OR fixed: {or_fixed}")

# Fix Private stations with no kanji
print("\n=== FIXING PRIVATE STATIONS WITH NO KANJI ===")
conn = sqlite3.connect(priv_path)
cur = conn.cursor()
priv_fixed = 0
for name_en, correct_jp in priv_kanji.items():
    # Match by name_en across all lines
    cur.execute(f'SELECT name_en, name_jp, line_name FROM "{priv_table}" WHERE name_en = ? AND (name_jp IS NULL OR name_jp = "" OR name_jp = "None")', (name_en,))
    rows = cur.fetchall()
    for row in rows:
        cur.execute(f'UPDATE "{priv_table}" SET name_jp = ? WHERE name_en = ? AND (name_jp IS NULL OR name_jp = "" OR name_jp = "None")', (correct_jp, name_en))
        print(f"  Private {row[2]}: {name_en} | None → {correct_jp}")
        priv_fixed += 1
conn.commit()
conn.close()
print(f"  Private fixed: {priv_fixed}")

# Summary
print(f"\n=== TOTAL FIXES ===")
print(f"  OR: {or_fixed}")
print(f"  Private: {priv_fixed}")
print(f"  Grand total this pass: {or_fixed + priv_fixed}")

# Verify: count remaining NULLs
print("\n=== REMAINING STATIONS WITH NO KANJI ===")
conn = sqlite3.connect(priv_path)
cur = conn.cursor()
cur.execute(f'SELECT name_en, line_name FROM "{priv_table}" WHERE name_jp IS NULL OR name_jp = "" OR name_jp = "None"')
remaining = cur.fetchall()
if remaining:
    for name_en, line_name in remaining:
        print(f"  {line_name}: {name_en}")
else:
    print("  None remaining!")
conn.close()

conn = sqlite3.connect(or_path)
cur = conn.cursor()
cur.execute(f'SELECT name_en, line_name FROM "{or_table}" WHERE name_jp IS NULL OR name_jp = "" OR name_jp = "None"')
remaining = cur.fetchall()
if remaining:
    for name_en, line_name in remaining:
        print(f"  {line_name}: {name_en}")
else:
    print("  None remaining!")
conn.close()
