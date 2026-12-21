import geopandas as gpd
import pandas as pd
import sys, math, re
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

# Read the full log
log_path = r'C:\Users\Carl\.letta\projects\B__02_GIT_CONNECTED_wiki\agent-tools\read-33a4c008-8c7f-4eed-8da2-35340c557bd3.txt'
with open(log_path, 'r', encoding='utf-8') as f:
    log = f.read()

# Parse STEP 2 to get all best_names and all original_names
step2 = log[log.find('STEP 2'):log.find('STEP 3')]
best_names = set()
original_names = set()
for line in step2.split('\n'):
    if '-> RENAME' in line:
        m = re.search(r"'([^']+)'", line)
        if m:
            best_names.add(m.group(1))
    
# Actually, let me parse more carefully
current_best = None
for line in step2.split('\n'):
    line = line.strip()
    m = re.search(r"best name: '([^']+)'", line)
    if m:
        current_best = m.group(1)
    if '-> RENAME' in line and current_best:
        before = line[:line.find('-> RENAME')].strip()
        tokens = [t.strip() for t in before.split('  ') if t.strip()]
        if 'Metro' in tokens:
            if len(tokens) >= 2:
                orig = ' '.join(tokens[1:])
                original_names.add(orig)
                best_names.add(current_best)

print(f"Best names (renamed TO): {sorted(best_names)}")
print(f"Original names (renamed FROM): {sorted(original_names)}")

# Find ALL Metro stations without a line code suffix
no_suffix = []
has_suffix = []
for idx, row in metro.iterrows():
    name = str(row.get('name_en', '')).strip()
    if re.search(r'\([A-Z]{1,2}\)$', name):
        has_suffix.append((idx, name, row.get('line_code',''), row.get('sequence','')))
    else:
        no_suffix.append((idx, name, row.get('line_code',''), row.get('sequence','')))

print(f"\nMetro stations WITH suffix: {len(has_suffix)}")
print(f"Metro stations WITHOUT suffix: {len(no_suffix)}")

print(f"\n=== Stations WITHOUT suffix that match a BEST NAME (still renamed) ===")
for idx, name, lc, seq in no_suffix:
    if name in best_names:
        print(f"  idx={idx} name='{name}' line={lc} seq={seq}")

print(f"\n=== Stations WITHOUT suffix that match an ORIGINAL NAME (already reversed) ===")
for idx, name, lc, seq in no_suffix:
    if name in original_names:
        print(f"  idx={idx} name='{name}' line={lc} seq={seq}")

print(f"\n=== Stations WITHOUT suffix that match NEITHER (possibly original or wrong) ===")
for idx, name, lc, seq in no_suffix:
    if name not in best_names and name not in original_names:
        print(f"  idx={idx} name='{name}' line={lc} seq={seq}")

# Now let me also check: are there any DUPLICATE names on the same line?
# This would indicate a wrong match from the first reverse script
print(f"\n=== DUPLICATE names on same line_code (possible wrong matches) ===")
from collections import Counter
line_name_counts = Counter()
for idx, row in metro.iterrows():
    name = str(row.get('name_en', '')).strip()
    lc = str(row.get('line_code', '')).strip()
    line_name_counts[(lc, name)] += 1

for (lc, name), count in line_name_counts.items():
    if count > 1:
        print(f"  line={lc} name='{name}' count={count}")
        for idx, row in metro.iterrows():
            if str(row.get('name_en','')).strip() == name and str(row.get('line_code','')).strip() == lc:
                print(f"    idx={idx} seq={row.get('sequence','')}")
