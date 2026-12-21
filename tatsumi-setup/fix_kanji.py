import sqlite3, sys, struct, os
sys.stdout.reconfigure(encoding='utf-8')

# ============================================
# FIX KANJI IN GEOPACKAGES
# Uses sqlite3 directly — NEVER geopandas to_file on existing .gpkg
# ============================================

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# ============================================
# METRO FIXES
# ============================================
metro_path = base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_table = '00_OKAMI METRO STATIOND'

# Format: (line_code, sequence, correct_name_jp, reason)
metro_fixes = [
    # D02: Hineno — 日野野 → 日根野
    ('D', 2, '日根野', 'Hineno kanji wrong: 日野野 → 日根野'),
    # D07: Tsukasa-hama — 南 → 司浜
    ('D', 7, '司浜', 'Tsukasa-hama kanji wrong: 南 → 司浜'),
    # C03: Nishi-Ishite — 石手 → 西石手
    ('C', 3, '西石手', 'Nishi-Ishite missing 西: 石手 → 西石手'),
    # C21: Chuo Nagashima — 鉄 → 中央長島
    ('C', 21, '中央長島', 'Chuo Nagashima kanji wrong: 鉄 → 中央長島'),
    # B08: Saki — 左記 → 崎
    ('B', 8, '崎', 'Saki kanji wrong: 左記 → 崎'),
    # I07: Sugamo-onsen — 温泉 → 巣鴨温泉
    ('I', 7, '巣鴨温泉', 'Sugamo-onsen kanji incomplete: 温泉 → 巣鴨温泉'),
    # I16: Asahimachi Chuo — 重友 → 旭町中央
    ('I', 16, '旭町中央', 'Asahimachi Chuo kanji wrong: 重友 → 旭町中央'),
    # I19: Kusanaga — 極楽町 → 草永
    ('I', 19, '草永', 'Kusanaga kanji wrong: 極楽町 → 草永'),
    # I20: Kachidoki — 真下 → 勝どき
    ('I', 20, '勝どき', 'Kachidoki kanji wrong: 真下 → 勝どき'),
    # I21: Tatsumi — 風 → 巽
    ('I', 21, '巽', 'Tatsumi kanji wrong: 風 → 巽'),
    # I05: Amatsumara-machi — 向日葵町 → 天津麻羅町
    ('I', 5, '天津麻羅町', 'Amatsumara-machi kanji wrong: 向日葵町 → 天津麻羅町'),
    # H07: Terao Tabata — 白檀町 → 寺尾田畑
    ('H', 7, '寺尾田畑', 'Terao Tabata kanji wrong: 白檀町 → 寺尾田畑'),
    # H21: Hiiragi-cho — 百道町 → 柊町
    ('H', 21, '柊町', 'Hiiragi-cho kanji wrong: 百道町 → 柊町'),
    # H26: Yui-tani — 波 → 結谷
    ('H', 26, '結谷', 'Yui-tani kanji wrong: 波 → 結谷'),
    # H27: Teruo — 輝夫 → 照夫 (still a person-like name but 照 is more place-appropriate)
    # Actually, let me leave Teruo for Carl to decide
    # K14: Yuki Daigaku — 裏町 → 由紀大学前
    ('K', 14, '由紀大学前', 'Yuki Daigaku kanji wrong: 裏町 → 由紀大学前'),
    # N17: Tokushige — 我龍橋 → 徳重
    ('N', 17, '徳重', 'Tokushige kanji wrong: 我龍橋 → 徳重'),
    # N27: Tama-Byakudou — 白檀町 → 百道町
    ('N', 27, '百道町', 'Tama-Byakudou kanji wrong: 白檀町 → 百道町'),
    # S18: Omi — 林城町 → 近江
    ('S', 18, '近江', 'Omi kanji wrong: 林城町 → 近江'),
    # S19: Kachidoki — 重忠 → 勝どき
    ('S', 19, '勝どき', 'Kachidoki kanji wrong: 重忠 → 勝どき'),
    # S29: Terao Tabata — 百道町 → 寺尾田畑
    ('S', 29, '寺尾田畑', 'Terao Tabata kanji wrong: 百道町 → 寺尾田畑'),
    # T04: Higashi Takanoko — 東高野子 → 東鷹子 (Takanoko is 鷹子 on T01)
    ('T', 4, '東鷹子', 'Higashi Takanoko kanji inconsistent: 東高野子 → 東鷹子'),
    # T37: Fix typo スパーワルド → スパーワールド
    # This is in the name_en field, not name_jp
]

# OR Main Line fixes
# Format: (line_name, sequence, correct_name_jp, reason)
or_fixes = [
    # OR Main Line D04: Kairyugawa — 旭島 → 海龍川
    ('OR Main Line', 4, '海龍川', 'Kairyugawa kanji wrong: 旭島 → 海龍川'),
    # OR Main Line D05: Minami Isaniwa — 伊佐爾波 → 南伊佐爾波
    ('OR Main Line', 5, '南伊佐爾波', 'Minami Isaniwa missing 南: 伊佐爾波 → 南伊佐爾波'),
]

# Private Railway fixes
# Format: (line_name, sequence, correct_name_jp, reason)
private_fixes = [
    # OT24: Hineno — 日野野 → 日根野
    ('Okaden Toyohama Line', 24, '日根野', 'Hineno kanji wrong: 日野野 → 日根野'),
]

def fix_metro_kanji():
    conn = sqlite3.connect(metro_path)
    cur = conn.cursor()
    fixed = 0
    for line_code, seq, correct_jp, reason in metro_fixes:
        cur.execute(f'SELECT name_en, name_jp FROM "{metro_table}" WHERE line_code = ? AND sequence = ?',
                    (line_code, seq))
        row = cur.fetchone()
        if row:
            old_jp = row[1] if row[1] else 'None'
            cur.execute(f'UPDATE "{metro_table}" SET name_jp = ? WHERE line_code = ? AND sequence = ?',
                        (correct_jp, line_code, seq))
            print(f"  Metro {line_code}{seq:02d}: {row[0]} | {old_jp} → {correct_jp} ({reason})")
            fixed += 1
        else:
            print(f"  SKIP Metro {line_code}{seq:02d}: not found")
    conn.commit()
    conn.close()
    return fixed

def fix_or_kanji():
    or_path = base + r'\OR Railways\OR Stations v5c.gpkg'
    conn = sqlite3.connect(or_path)
    cur = conn.cursor()
    fixed = 0
    for line_name, seq, correct_jp, reason in or_fixes:
        cur.execute('SELECT name_en, name_jp FROM "OR Stations" WHERE line_name = ? AND sequence = ?',
                    (line_name, seq))
        row = cur.fetchone()
        if row:
            old_jp = row[1] if row[1] else 'None'
            cur.execute('UPDATE "OR Stations" SET name_jp = ? WHERE line_name = ? AND sequence = ?',
                        (correct_jp, line_name, seq))
            print(f"  OR {line_name} {seq}: {row[0]} | {old_jp} → {correct_jp} ({reason})")
            fixed += 1
        else:
            print(f"  SKIP OR {line_name} {seq}: not found")
    conn.commit()
    conn.close()
    return fixed

def fix_private_kanji():
    priv_path = base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
    conn = sqlite3.connect(priv_path)
    cur = conn.cursor()
    fixed = 0
    for line_name, seq, correct_jp, reason in private_fixes:
        cur.execute('SELECT name_en, name_jp FROM "Private Railways Stations" WHERE line_name = ? AND sequence = ?',
                    (line_name, seq))
        row = cur.fetchone()
        if row:
            old_jp = row[1] if row[1] else 'None'
            cur.execute('UPDATE "Private Railways Stations" SET name_jp = ? WHERE line_name = ? AND sequence = ?',
                        (correct_jp, line_name, seq))
            print(f"  Private {line_name} {seq}: {row[0]} | {old_jp} → {correct_jp} ({reason})")
            fixed += 1
        else:
            print(f"  SKIP Private {line_name} {seq}: not found")
    conn.commit()
    conn.close()
    return fixed

def fix_typo():
    """Fix the スパーワルド typo in Metro T37"""
    conn = sqlite3.connect(metro_path)
    cur = conn.cursor()
    cur.execute(f'SELECT name_en FROM "{metro_table}" WHERE line_code = ? AND sequence = ?', ('T', 37))
    row = cur.fetchone()
    if row and 'スパーワルド' in row[0]:
        new_name = row[0].replace('スパーワルド', 'スパーワールド')
        cur.execute(f'UPDATE "{metro_table}" SET name_en = ? WHERE line_code = ? AND sequence = ?',
                    (new_name, 'T', 37))
        print(f"  Metro T37: fixed typo in name_en: {row[0]} → {new_name}")
        conn.commit()
        return 1
    conn.close()
    return 0

print("=== FIXING METRO KANJI ===")
m = fix_metro_kanji()
print(f"\n=== FIXING OR KANJI ===")
o = fix_or_kanji()
print(f"\n=== FIXING PRIVATE KANJI ===")
p = fix_private_kanji()
print(f"\n=== FIXING TYPO ===")
t = fix_typo()

print(f"\n=== TOTAL: {m + o + p + t} fixes applied ===")

# Report remaining issues that need Carl's input
print("\n=== REMAINING ISSUES NEEDING CARL'S INPUT ===")
print("1. Iroha (A10/D15): 彩華 — is this intentional or should it be いろは?")
print("2. Koe-Tamade (D20): 肥玉出 — what should the correct kanji be?")
print("3. Teruo (H27): 輝夫 — person's name, is this intentional?")
print("4. Line H missing station 23 (goes 22→24)")
print("5. ~70 Private stations with NO kanji (Gomyo Railway, Sugitetsu, Matsubara Electric)")
print("6. Saki (B08): I set it to 崎 — is this correct?")
