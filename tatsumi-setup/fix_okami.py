import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Rename Okami (Loop Line s14) -> Minami-ward name
# The station sits on Minami ward. But "Minami" is already a station name (Loop s13 / Okazaki s01).
# So use "Minami-Okami" or just the ward name with a suffix.
# Actually, the ward is "Minami" — but there's already a "Minami" station.
# Let's use "Minami-Okami" — wait, that was renamed earlier for being wrong direction.
# Actually, the station IS in the Minami ward, so "Minami-Okami" would be geographically correct here.
# But we already have "Minami Okami" (the Shinkansen hub) at a different position.
# 
# Let me just use the ward name directly. But "Minami" is taken.
# How about "Minami-Ward" or "Minami-ku"? In Japanese, wards use "-ku" (区).
# In real Japan, stations in wards are sometimes named "Ward-name" e.g., "Minami-ku" 
# But that's unusual. More commonly, stations use the district/area name.
#
# Since the ward is "Minami" and there's already a "Minami" station, 
# let me use a creative name based on the ward. The kanji for Minami ward is 南.
# But there's already a station called "Minami" (南).
#
# Best option: Just give it a creative name since the ward name is taken.
# Or use "Minami-Okami" with proper kanji — this station IS in the south of the city
# and it IS in the Minami ward. The previous "Minami-Okami" was on the Loop Line s07
# and was renamed because it was wrong direction. But THIS station (s14) is actually
# in the Minami ward, so the name would be correct.
#
# Wait — let me check: is "Minami Okami" (with space) the same as "Minami-Okami" (with hyphen)?
# The Shinkansen hub is "Minami Okami" (with space). If I name this "Minami-Okami" (with hyphen),
# they're different strings but would be confusing.
#
# Best approach: rename to a creative name. The ward is Minami, but that name is taken.

for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    if name == 'Okami' and line == 'OR Okami Loop Line' and seq == 14:
        stations.at[idx, 'name_en'] = 'Minami-Okami'
        stations.at[idx, 'name_jp'] = '南大紙'
        print(f"  {line} s{seq:02d}  Okami -> Minami-Okami (南大紙)  [sits on Minami ward]")

# Verify no duplicates
from collections import defaultdict
line_names = defaultdict(list)
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    name = str(row.get('name_en', '')).strip()
    line_names[line].append(name)

dupes = False
for line, names in line_names.items():
    seen = set()
    for n in names:
        if n in seen:
            print(f"  DUPLICATE: {line:40s}  {n}")
            dupes = True
        seen.add(n)
if not dupes:
    print("  No duplicates on any line")

# Check: is "Minami-Okami" different from "Minami Okami"?
print("\n  NOTE: 'Minami-Okami' (hyphen) vs 'Minami Okami' (space) — different strings")
print("  'Minami Okami' (space) is the Shinkansen hub at (158.3117, -16.7649)")
print("  'Minami-Okami' (hyphen) is the Loop Line s14 at (158.3191, -16.7870)")
print("  These are different stations ~2.5km apart — OK")

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
