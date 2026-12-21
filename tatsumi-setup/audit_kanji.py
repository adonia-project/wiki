import sqlite3, sys, struct
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load all stations from all 3 GeoPackages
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

total = len(stations)
no_kanji = []
has_kanji = []

for sys_name, line, name_en, name_jp in stations:
    if not name_jp or name_jp == 'None' or name_jp == '':
        no_kanji.append((sys_name, line, name_en))
    else:
        has_kanji.append((sys_name, line, name_en, name_jp))

print(f"Total stations: {total}")
print(f"Has kanji: {len(has_kanji)}")
print(f"No kanji: {len(no_kanji)}")

if no_kanji:
    print(f"\n=== NO KANJI ({len(no_kanji)}) ===")
    for sys_name, line, name in sorted(no_kanji, key=lambda x: (x[0], x[2])):
        print(f"  {name:35s} | {sys_name:8s} | {line}")

# Check for kanji mismatches: same name_en, different name_jp across systems
print(f"\n=== KANJI MISMATCHES (same English name, different kanji) ===")
name_to_kanji = defaultdict(set)
name_to_lines = defaultdict(list)
for sys_name, line, name_en, name_jp in has_kanji:
    name_to_kanji[name_en].add(name_jp)
    name_to_lines[name_en].append((sys_name, line, name_jp))

mismatches = {name: kjs for name, kjs in name_to_kanji.items() if len(kjs) > 1}
if mismatches:
    print(f"  {len(mismatches)} names with mismatched kanji:\n")
    for name, kjs in sorted(mismatches.items()):
        print(f"  {name}:")
        for sys_name, line, jp in name_to_lines[name]:
            print(f"    {jp:15s} | {sys_name:8s} | {line}")
        print()
else:
    print("  None found.")

# Also check: kanji that seem wrong for the English name
# (basic check: if the kanji contains characters that don't match the reading at all)
print(f"\n=== POTENTIAL READING ISSUES ===")
# Check for empty/whitespace kanji
weird = []
for sys_name, line, name_en, name_jp in has_kanji:
    if name_jp.strip() == '':
        weird.append((name_en, name_jp, sys_name, line, 'empty'))
    elif name_jp == 'None':
        weird.append((name_en, name_jp, sys_name, line, 'None string'))

if weird:
    for name, jp, sys_name, line, issue in weird:
        print(f"  {name:35s} | {jp:10s} | {sys_name} | {line} | {issue}")
else:
    print("  None found.")
