import sqlite3, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load all stations
stations = []

# OR
conn = sqlite3.connect(base + r'\OR Railways\OR Stations v5c.gpkg')
cur = conn.cursor()
cur.execute('SELECT name_en, name_jp, line_name FROM "OR Stations"')
for name_en, name_jp, line_name in cur.fetchall():
    stations.append(('OR', line_name, name_en, name_jp))
conn.close()

# Metro
conn = sqlite3.connect(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
mt = cur.fetchone()[0]
cur.execute(f'SELECT name_en, name_jp, line_code FROM "{mt}"')
for name_en, name_jp, line_code in cur.fetchall():
    stations.append(('Metro', f'Line {line_code}', name_en, name_jp))
conn.close()

# Private
conn = sqlite3.connect(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
cur = conn.cursor()
cur.execute('SELECT name_en, name_jp, line_name FROM "Private Railways Stations"')
for name_en, name_jp, line_name in cur.fetchall():
    stations.append(('Private', line_name, name_en, name_jp))
conn.close()

# ============================================================
# Apply Carl's fixes for the 6 mismatches
# ============================================================
fixes = [
    # (system, line_contains, name_en, correct_kanji)
    ('Private', 'Tokuden Sakae', 'Chuo Nagashima', '中央長島'),
    ('OR', 'Iwashi', 'Imaichi-Meimon', '今市名門'),
    ('OR', 'Okami Loop', 'Minami Isaniwa', '南伊佐爾波'),
    ('OR', 'Minato', 'Naka', '中'),
    ('Private', 'Akitetsu Akita', 'Narita', '成田'),
    ('OR', 'Ishite', 'Nishi-Ishite', '西石手'),
]

# Also fix the clearly wrong ones from the audit
fixes += [
    # Inoko: OR Loop has 山 → should be 亥の子
    ('OR', 'Okami Loop', 'Inoko', '亥の子'),
    # Kairyugawa: OR Loop has 旭島 → should be 海龍川
    ('OR', 'Okami Loop', 'Kairyugawa', '海龍川'),
    # Toyohashiba: Matsubara has 佐奈森 → should be 豊橋場
    ('Private', 'Matsubara Electric Railway', 'Toyohashiba', '豊橋場'),
]

# Apply fixes
applied_fixes = []
for sys_name, line_contains, name_en, correct_kanji in fixes:
    if sys_name == 'OR':
        path = base + r'\OR Railways\OR Stations v5c.gpkg'
        table = 'OR Stations'
    elif sys_name == 'Metro':
        path = base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
        conn_tmp = sqlite3.connect(path)
        cur_tmp = conn_tmp.cursor()
        cur_tmp.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
        table = cur_tmp.fetchone()[0]
        conn_tmp.close()
    else:
        path = base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
        table = 'Private Railways Stations'

    conn = sqlite3.connect(path)
    cur = conn.cursor()
    if sys_name == 'Metro':
        cur.execute(f'SELECT fid, name_jp, line_code FROM "{table}" WHERE name_en = ?', (name_en,))
        for fid, old_jp, lc in cur.fetchall():
            if old_jp != correct_kanji:
                cur.execute(f'UPDATE "{table}" SET name_jp = ? WHERE fid = ?', (correct_kanji, fid))
                applied_fixes.append((name_en, old_jp, correct_kanji, sys_name, f'Line {lc}'))
    else:
        cur.execute(f'SELECT fid, name_jp, line_name FROM "{table}" WHERE name_en = ? AND line_name LIKE ?', (name_en, f'%{line_contains}%'))
        for fid, old_jp, ln in cur.fetchall():
            if old_jp != correct_kanji:
                cur.execute(f'UPDATE "{table}" SET name_jp = ? WHERE fid = ?', (correct_kanji, fid))
                applied_fixes.append((name_en, old_jp, correct_kanji, sys_name, ln))
    conn.commit()
    conn.close()

# Also add kanji for the 4 missing ones
# Oguni → 小国 (real Japanese place name)
# Oyamada → 大山田 (real Japanese place name)
# Nagashima Honcho / Nagashima-Honcho → 長島本町
missing_fixes = [
    ('OR', None, 'Oguni', '小国', base + r'\OR Railways\OR Stations v5c.gpkg', 'OR Stations'),
    ('OR', None, 'Oyamada', '大山田', base + r'\OR Railways\OR Stations v5c.gpkg', 'OR Stations'),
    ('Private', None, 'Nagashima Honcho', '長島本町', base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', 'Private Railways Stations'),
    ('Private', None, 'Nagashima-Honcho', '長島本町', base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', 'Private Railways Stations'),
]

for sys_name, _, name_en, kanji, path, table in missing_fixes:
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute(f'SELECT fid, name_jp FROM "{table}" WHERE name_en = ?', (name_en,))
    for fid, old_jp in cur.fetchall():
        cur.execute(f'UPDATE "{table}" SET name_jp = ? WHERE fid = ?', (kanji, fid))
        applied_fixes.append((name_en, old_jp or 'None', kanji, sys_name, name_en))
    conn.commit()
    conn.close()

print(f"{'='*60}")
print(f"KANJI FIXES APPLIED: {len(applied_fixes)}")
print(f"{'='*60}")
for name, old, new, sys_name, line in applied_fixes:
    print(f"  {name:25s} | {old or 'None':10s} -> {new:10s} | {sys_name:8s} | {line}")

# ============================================================
# Now do a FULL audit of ALL kanji
# ============================================================
# Reload all stations after fixes
all_stations = []

conn = sqlite3.connect(base + r'\OR Railways\OR Stations v5c.gpkg')
cur = conn.cursor()
cur.execute('SELECT name_en, name_jp, line_name FROM "OR Stations"')
for name_en, name_jp, line_name in cur.fetchall():
    all_stations.append(('OR', line_name, name_en, name_jp))
conn.close()

conn = sqlite3.connect(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
mt = cur.fetchone()[0]
cur.execute(f'SELECT name_en, name_jp, line_code FROM "{mt}"')
for name_en, name_jp, line_code in cur.fetchall():
    all_stations.append(('Metro', f'Line {line_code}', name_en, name_jp))
conn.close()

conn = sqlite3.connect(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
cur = conn.cursor()
cur.execute('SELECT name_en, name_jp, line_name FROM "Private Railways Stations"')
for name_en, name_jp, line_name in cur.fetchall():
    all_stations.append(('Private', line_name, name_en, name_jp))
conn.close()

# 1. Check missing kanji
no_kanji = [(s,l,n,j) for s,l,n,j in all_stations if not j or j == 'None' or j == '']

# 2. Check mismatches (same name_en, different name_jp)
name_to_kanji = defaultdict(set)
name_to_lines = defaultdict(list)
for s, l, n, j in all_stations:
    if j and j != 'None' and j != '':
        name_to_kanji[n].add(j)
        name_to_lines[n].append((s, l, j))

mismatches = {n: kjs for n, kjs in name_to_kanji.items() if len(kjs) > 1}

# 3. Check for renamed stations that might have wrong kanji
# (stations we renamed in this session — check if kanji still makes sense)
renamed_stations = {
    'Tachikawa': '立川',  # Wakabasaki → Tachikawa — old kanji was 若葉崎
    'Akihara': '秋原',
    'Tsubakihara': '椿原',
    'Kurosaki': '黒崎',
    'Kawahara': '川原',
    'Samukawa': '寒川',
    'Akihama': '秋浜',
    'Tsubakiyama': '椿山',
    'Nagisahara': '渚原',
    'Minaminishio': '南西尾',
    'Nishiura': '西浦',
}

# Check which renamed stations have kanji that doesn't match
renamed_issues = []
for s, l, n, j in all_stations:
    if n in renamed_stations:
        expected = renamed_stations[n]
        if j != expected:
            renamed_issues.append((n, j, expected, s, l))

print(f"\n{'='*60}")
print(f"FULL AUDIT RESULTS")
print(f"{'='*60}")

print(f"\n--- MISSING KANJI: {len(no_kanji)} ---")
for s, l, n, j in no_kanji:
    print(f"  {n:35s} | {s:8s} | {l}")

print(f"\n--- KANJI MISMATCHES: {len(mismatches)} ---")
for n, kjs in sorted(mismatches.items()):
    print(f"  {n}:")
    for s, l, j in name_to_lines[n]:
        print(f"    {j:15s} | {s:8s} | {l}")

print(f"\n--- RENAMED STATIONS WITH WRONG KANJI: {len(renamed_issues)} ---")
for n, jp, expected, s, l in renamed_issues:
    print(f"  {n:20s} | has: {jp or 'None':10s} | expected: {expected:10s} | {s} | {l}")

# Print all renamed stations and their current kanji
print(f"\n--- ALL RENAMED STATIONS (current kanji status) ---")
for n, expected in sorted(renamed_stations.items()):
    entries = [(s,l,j) for s,l,ne,j in all_stations if ne == n]
    for s, l, j in entries:
        status = 'OK' if j == expected else f'*** WRONG (expected {expected}) ***'
        print(f"  {n:20s} | {j or 'None':10s} | {s:8s} | {l} | {status}")
