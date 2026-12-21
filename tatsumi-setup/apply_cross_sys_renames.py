import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# 1. Metro changes: D07, H26, C03
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

changes = [
    ('D', 7, 'Minami', 'Tsukasa-hama'),
    ('H', 26, 'Nami', 'Yui-tani'),
    ('C', 3, 'Ishite', 'Nishi-Ishite'),
]

for lc, seq, old_expected, new_name in changes:
    mask = (metro['line_code'] == lc) & (metro['sequence'] == seq)
    if len(metro[mask]) > 0:
        idx = metro[mask].index[0]
        old = metro.at[idx, 'name_en']
        metro.at[idx, 'name_en'] = new_name
        print(f"  Metro {lc}{seq}: '{old}' -> '{new_name}'")
    else:
        print(f"  Metro {lc}{seq}: NOT FOUND")

metro.to_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
print("  Metro saved")

# 2. OR changes: Main Line seq4, Main Line seq5, Okami Loop Line seq8, Minato Line seq1
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')

or_changes = [
    ('OR Main Line', 4, 'Asahijima', 'Kairyugawa'),
    ('OR Main Line', 5, 'Isaniwa', 'Minami Isaniwa'),
    ('OR Okami Loop Line', 8, 'Yama', 'Inoko'),
    ('OR Minato Line', 1, 'Minato', 'Naka'),
]

for line_name, seq, old_expected, new_name in or_changes:
    mask = (or_s['line_name'] == line_name) & (or_s['sequence'] == seq)
    if len(or_s[mask]) > 0:
        idx = or_s[mask].index[0]
        old = or_s.at[idx, 'name_en']
        or_s.at[idx, 'name_en'] = new_name
        print(f"  OR {line_name} seq{seq}: '{old}' -> '{new_name}'")
    else:
        print(f"  OR {line_name} seq{seq}: NOT FOUND")

or_s.to_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations', driver='GPKG')
print("  OR saved")

# Verify
print("\n=== VERIFICATION ===")
metro2 = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
or2 = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')

for lc, seq, _, new_name in changes:
    row = metro2[(metro2['line_code'] == lc) & (metro2['sequence'] == seq)]
    print(f"  Metro {lc}{seq}: {row.iloc[0]['name_en'] if len(row) else 'NOT FOUND'}")

for line_name, seq, _, new_name in or_changes:
    row = or2[(or2['line_name'] == line_name) & (or2['sequence'] == seq)]
    print(f"  OR {line_name} seq{seq}: {row.iloc[0]['name_en'] if len(row) else 'NOT FOUND'}")
