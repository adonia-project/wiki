import geopandas as gpd, sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')

print(f"OR Stations: {len(or_s)} rows")
print(f"\n=== ALL OR LINES ===")
for ln in sorted(or_s['line_name'].unique()):
    subset = or_s[or_s['line_name'] == ln].sort_values('sequence')
    # Check for blank/null/unnamed
    blank = subset[subset['name_en'].isna() | (subset['name_en'] == '') | (subset['name_en'] == 'Unnamed') | (subset['name_en'] == 'nan') | (subset['name_en'].str.strip() == '')]
    print(f"  {ln}: {len(subset)} stations, {len(blank)} blank")

print("\n=== STATIONS WITH BLANK/NONE NAMES ===")
blank_all = or_s[or_s['name_en'].isna() | (or_s['name_en'] == '') | (or_s['name_en'] == 'Unnamed') | (or_s['name_en'] == 'nan')]
print(f"Total blank: {len(blank_all)}")
for _, r in blank_all.sort_values(['line_name', 'sequence']).iterrows():
    print(f"  line={r['line_name']}  seq={r['sequence']}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  pref={r.get('prefecture','')}  muni={r.get('municipality','')}")

# Also check for lines containing "nishi" or "harujima" in name
print("\n=== LINES WITH 'NISHI' OR 'HARUJIMA' ===")
for ln in or_s['line_name'].unique():
    if 'nishi' in ln.lower() or 'harujima' in ln.lower():
        subset = or_s[or_s['line_name'] == ln].sort_values('sequence')
        print(f"\n  {ln}: {len(subset)} stations")
        for _, r in subset.iterrows():
            name = r['name_en'] if r['name_en'] else '<BLANK>'
            print(f"    seq={int(r['sequence']):>3}  {name:<30s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  {r.get('municipality','')}, {r.get('prefecture','')}")

# Check for any stations in Miyagi Prefecture
print("\n=== STATIONS IN MIYAGI PREFECTURE ===")
miyagi = or_s[or_s['prefecture'] == 'Miyagi Prefecture']
if len(miyagi) > 0:
    for _, r in miyagi.sort_values(['line_name', 'sequence']).iterrows():
        name = r['name_en'] if r['name_en'] else '<BLANK>'
        print(f"  line={r['line_name']}  seq={int(r['sequence']):>3}  {name:<30s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  {r.get('municipality','')}")
else:
    print("  None found")

# Check for any new lines that might have been recently added
print("\n=== ALL LINES WITH STATION COUNTS ===")
for ln in sorted(or_s['line_name'].unique()):
    subset = or_s[or_s['line_name'] == ln]
    prefs = sorted(subset['prefecture'].dropna().unique())
    print(f"  {ln}: {len(subset)} stations  prefs={prefs}")
