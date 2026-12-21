import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

print("=== FULL NAME AUDIT ===\n")

issues = []

for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    kanji = str(row.get('name_jp', '')).strip()
    
    problems = []
    
    # Check for numbers
    if re.search(r'\d', name):
        problems.append(f"CONTAINS NUMBER: '{name}'")
    
    # Check for stray/special characters
    if re.search(r'[^a-zA-Z\- ]', name):
        problems.append(f"SPECIAL CHARS: '{name}'")
    
    # Check for double hyphens
    if '--' in name:
        problems.append(f"DOUBLE HYPHEN: '{name}'")
    
    # Check for leading/trailing hyphens
    if name.startswith('-') or name.endswith('-'):
        problems.append(f"STRAY HYPHEN: '{name}'")
    
    # Check for repeated words (Ki-ki, Kawa-kawa, etc.)
    parts = name.lower().split('-')
    if len(parts) >= 2:
        for i in range(len(parts)-1):
            if parts[i] == parts[i+1] and parts[i] != '':
                problems.append(f"REPEATED WORD: '{name}'")
    
    # Check for standalone single words that look like fragments
    # Check for very short names (less than 2 chars)
    if len(name) < 2:
        problems.append(f"TOO SHORT: '{name}'")
    
    # Check for empty names
    if not name or name == 'nan' or name == 'None':
        problems.append(f"EMPTY/NULL NAME")
    
    # Check for names that are just directionals
    if name in ['Higashi', 'Nishi', 'Minami', 'Kita']:
        problems.append(f"BARE DIRECTIONAL: '{name}'")
    
    # Check for names with spaces that look like fragments
    parts_space = name.split()
    if len(parts_space) > 3:
        problems.append(f"TOO MANY WORDS: '{name}'")
    
    # Check for mixed case issues
    if name != name.strip():
        problems.append(f"WHITESPACE: '{name}'")
    
    # Check for names that look like "XX-YY" where both parts are the same
    if '-' in name:
        parts = name.split('-')
        if len(parts) == 2 and parts[0].lower() == parts[1].lower():
            problems.append(f"DUPLICATE PARTS: '{name}'")
    
    # Check for names ending in just a directional
    if re.match(r'^[a-zA-Z]+-(Higashi|Nishi|Minami|Kita)$', name):
        problems.append(f"BASE-DIRECTION PATTERN: '{name}'")
    
    # Check for weird patterns like "XX-XX" with similar prefixes
    if '-' in name:
        parts = name.split('-')
        for p in parts:
            if len(p) <= 1:
                problems.append(f"FRAGMENT PART: '{name}' (part '{p}' too short)")
    
    if problems:
        issues.append({
            'line': line, 'seq': seq, 'name': name, 'kanji': kanji,
            'problems': problems
        })

# Print results
if issues:
    print(f"  FOUND {len(issues)} STATIONS WITH ISSUES:\n")
    for issue in issues:
        print(f"  {issue['line']:40s} s{issue['seq']:02d}  {issue['name']:30s}  {issue['kanji']:16s}")
        for p in issue['problems']:
            print(f"    -> {p}")
        print()
else:
    print("  No issues found!")

# Also print all names for visual review
print("\n=== ALL STATION NAMES (sorted by line) ===\n")
from collections import defaultdict
by_line = defaultdict(list)
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    kanji = str(row.get('name_jp', '')).strip()
    by_line[line].append((seq, name, kanji))

for line in sorted(by_line.keys()):
    entries = sorted(by_line[line])
    print(f"\n--- {line} ({len(entries)} stations) ---")
    for seq, name, kanji in entries:
        print(f"  s{seq:02d}  {name:30s}  {kanji}")
