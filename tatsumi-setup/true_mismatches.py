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

def lcs(s1, s2):
    m = [[0]*(len(s2)+1) for _ in range(len(s1)+1)]
    longest = 0
    for i in range(1, len(s1)+1):
        for j in range(1, len(s2)+1):
            if s1[i-1] == s2[j-1]:
                m[i][j] = m[i-1][j-1]+1
                if m[i][j] > longest: longest = m[i][j]
    return longest

# Load OR and Metro stations only (hybrid system: these should match)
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

# Filter: skip translations, check match
translations = ['city hall', 'park', 'center', 'national diet', 'stadium',
                'university', 'college', 'terminal', 'airport', 'daigaku',
                'gakushuin', 'taiikukan', 'museum']

mismatches = []
for sys_name, line, name_en, name_jp in stations:
    if not name_jp or name_jp == 'None' or name_jp == '':
        continue

    en_clean = name_en
    en_clean = re.sub(r'\s*\(.*?\)', '', en_clean)
    en_clean = re.sub(r'\s*Airport.*$', '', en_clean, flags=re.IGNORECASE)
    en_clean = re.sub(r'\s*Terminal.*$', '', en_clean, flags=re.IGNORECASE)

    if any(t in name_en.lower() for t in translations):
        continue

    try:
        romaji = kanji_to_romaji(name_jp)
    except:
        continue

    en_norm = normalize(en_clean)
    jp_norm = normalize(romaji)

    if en_norm == jp_norm:
        continue

    overlap = lcs(en_norm, jp_norm)
    shorter = min(len(en_norm), len(jp_norm))
    if shorter == 0: continue
    ratio = overlap / shorter

    if ratio < 0.5:
        mismatches.append((sys_name, line, name_en, name_jp, romaji, ratio))

print(f"OR + Metro TRUE MISMATCHES (<50% match): {len(mismatches)}")
print(f"{'='*100}")
print(f"{'ENGLISH':30s} | {'KANJI':10s} | {'KANJI ROMAJI':20s} | {'MATCH':5s} | SYSTEM | LINE")
print("-" * 100)
for s, l, en, jp, romaji, ratio in sorted(mismatches, key=lambda x: x[5]):
    print(f"  {en:28s} | {jp:10s} | {romaji:20s} | {ratio*100:.0f}%  | {s:8s} | {l}")
