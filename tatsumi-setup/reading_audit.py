import sqlite3, sys, re
import pykakasi
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

kks = pykakasi.kakasi()

def kanji_to_romaji(kanji):
    """Convert kanji to romaji using pykakasi"""
    result = kks.convert(kanji)
    romaji = ''.join(item['hepburn'] for item in result)
    return romaji

def normalize(s):
    """Normalize for comparison: lowercase, remove hyphens, spaces, parens, punctuation"""
    s = s.lower()
    s = re.sub(r'[-\s（）\(\)]', '', s)
    s = re.sub(r'[^\w]', '', s)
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

print(f"Total stations: {len(stations)}")
print(f"Checking English name vs kanji reading...\n")

mismatches = []
no_kanji = []

for sys_name, line, name_en, name_jp in stations:
    if not name_jp or name_jp == 'None' or name_jp == '':
        no_kanji.append((sys_name, line, name_en))
        continue

    # Get romaji from kanji
    try:
        romaji = kanji_to_romaji(name_jp)
    except:
        continue

    # Normalize both for comparison
    en_norm = normalize(name_en)
    jp_norm = normalize(romaji)

    # Check if they match
    # Some stations have suffixes like "Airport", "Terminal 1/2" etc that won't be in kanji
    # Also company prefixes like "Fukukyu", "Matsubara" etc
    # And parenthetical line codes like "(H)", "(M)"

    # Strip common English suffixes that don't have kanji equivalents
    en_clean = name_en
    en_clean = re.sub(r'\s*\(.*?\)', '', en_clean)  # remove parentheticals
    en_clean = re.sub(r'\s*Airport.*$', '', en_clean, flags=re.IGNORECASE)  # remove Airport
    en_clean = re.sub(r'\s*Terminal.*$', '', en_clean, flags=re.IGNORECASE)  # remove Terminal
    en_clean = re.sub(r'^(OR|Metro|Tokuden|Toukai|Okaden|Akitetsu|Fukukyu|Fukuden|Yometsu|Yometetsu|Sanshi|Matsubara|Sugitetsu|Gomyo)\s+', '', en_clean)  # remove company prefix

    en_norm = normalize(en_clean)

    if en_norm != jp_norm:
        # Check if one is a substring of the other (partial match)
        if en_norm in jp_norm or jp_norm in en_norm:
            # Partial match — probably OK (suffix/prefix difference)
            continue
        mismatches.append((sys_name, line, name_en, name_jp, romaji, en_norm, jp_norm))

print(f"Missing kanji: {len(no_kanji)}")
print(f"Reading mismatches: {len(mismatches)}")

if no_kanji:
    print(f"\n--- MISSING KANJI ---")
    for s, l, n in no_kanji:
        print(f"  {n:35s} | {s:8s} | {l}")

print(f"\n--- READING MISMATCHES ({len(mismatches)}) ---")
print(f"{'ENGLISH':35s} | {'KANJI':12s} | {'KANJI ROMAJI':20s} | {'EN NORM':15s} | {'JP NORM':15s} | SYSTEM | LINE")
print("-" * 150)
for s, l, en, jp, romaji, en_n, jp_n in sorted(mismatches, key=lambda x: (x[0], x[2])):
    print(f"  {en:33s} | {jp:12s} | {romaji:20s} | {en_n:15s} | {jp_n:15s} | {s:8s} | {l}")
