import sqlite3, sys, re
import pykakasi
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
kks = pykakasi.kakasi()

def kanji_to_romaji(kanji):
    result = kks.convert(kanji)
    return ''.join(item['hepburn'] for item in result)

def normalize(s):
    s = s.lower()
    s = re.sub(r'[-\s（）\(\)]', '', s)
    s = re.sub(r'[^\w]', '', s)
    # Normalize long vowels: ō→o, ū→u
    s = s.replace('ō','o').replace('ū','u')
    return s

# Load all stations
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

conn = sqlite3.connect(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
cur = conn.cursor()
cur.execute('SELECT name_en, name_jp, line_name FROM "Private Railways Stations"')
for name_en, name_jp, line_name in cur.fetchall():
    stations.append(('Private', line_name, name_en, name_jp))
conn.close()

# English translations — skip these (they're intentional translations, not transliterations)
translations = {'city hall', 'park', 'center', 'terminal', 'stadium', 'university', 'college',
                'national diet', 'otemachi', 'airport', 'daigaku', 'gakushuin', 'taiikukan',
                'sentaa', 'kouen', 'daigakumae', 'gakuinmae'}

# Check each station
real_mismatches = []
long_vowel_only = []
partial_match = []
translations_list = []

for sys_name, line, name_en, name_jp in stations:
    if not name_jp or name_jp == 'None' or name_jp == '':
        continue

    # Clean English name: remove company prefix, parentheticals, suffixes
    en_clean = name_en
    en_clean = re.sub(r'\s*\(.*?\)', '', en_clean)
    en_clean = re.sub(r'\s*Airport.*$', '', en_clean, flags=re.IGNORECASE)
    en_clean = re.sub(r'\s*Terminal.*$', '', en_clean, flags=re.IGNORECASE)
    en_clean = re.sub(r'^(OR|Metro|Tokuden|Toukai|Okaden|Akitetsu|Fukukyu|Fukuden|Yometsu|Yometetsu|Sanshi|Matsubara|Sugitetsu|Gomyo)\s+', '', en_clean)

    # Check if it's a translation
    en_lower = name_en.lower()
    is_translation = any(t in en_lower for t in ['city hall', 'park', 'center', 'national diet',
                         'stadium', 'university', 'college', 'terminal', 'airport',
                         'daigaku', 'gakushuin', 'taiikukan'])

    try:
        romaji = kanji_to_romaji(name_jp)
    except:
        continue

    en_norm = normalize(en_clean)
    jp_norm = normalize(romaji)

    if en_norm == jp_norm:
        continue

    if is_translation:
        translations_list.append((sys_name, line, name_en, name_jp, romaji))
        continue

    # Check if it's just a long vowel difference
    if en_norm == jp_norm:
        continue

    # Check overlap: how many characters match?
    # Find the longest common substring
    def lcs(s1, s2):
        m = [[0] * (len(s2)+1) for _ in range(len(s1)+1)]
        longest = 0
        for i in range(1, len(s1)+1):
            for j in range(1, len(s2)+1):
                if s1[i-1] == s2[j-1]:
                    m[i][j] = m[i-1][j-1] + 1
                    if m[i][j] > longest:
                        longest = m[i][j]
        return longest

    overlap = lcs(en_norm, jp_norm)
    shorter = min(len(en_norm), len(jp_norm))

    if shorter == 0:
        continue

    match_ratio = overlap / shorter

    if match_ratio >= 0.6:
        # Partial match — probably just a suffix/prefix difference
        partial_match.append((sys_name, line, name_en, name_jp, romaji, en_norm, jp_norm, match_ratio))
    else:
        # Real mismatch — kanji reading is completely different from English name
        real_mismatches.append((sys_name, line, name_en, name_jp, romaji, en_norm, jp_norm, match_ratio))

print(f"Total stations checked: {len(stations)}")
print(f"Translations (skipped): {len(translations_list)}")
print(f"Partial match (≥60% overlap, likely OK): {len(partial_match)}")
print(f"REAL MISMATCHES (<60% overlap): {len(real_mismatches)}")

print(f"\n{'='*80}")
print(f"REAL MISMATCHES — KANJI DOESN'T MATCH ENGLISH NAME ({len(real_mismatches)})")
print(f"{'='*80}")
print(f"{'ENGLISH':30s} | {'KANJI':10s} | {'ROMAJI':20s} | {'MATCH':5s} | SYSTEM | LINE")
print("-" * 120)
for s, l, en, jp, romaji, en_n, jp_n, ratio in sorted(real_mismatches, key=lambda x: x[7]):
    print(f"  {en:28s} | {jp:10s} | {romaji:20s} | {ratio*100:.0f}% | {s:8s} | {l}")
