import geopandas as gpd, sys, re, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')

print(f"OR Stations: {len(or_s)} rows")
print(f"Private Stations: {len(priv)} rows")

# Check OR lines
print("\n=== OR LINES ===")
for ln in sorted(or_s['line_name'].unique()):
    subset = or_s[or_s['line_name'] == ln].sort_values('sequence')
    unnamed = subset[subset['name_en'].isna() | (subset['name_en'] == '') | (subset['name_en'] == 'Unnamed')]
    print(f"  {ln}: {len(subset)} stations, {len(unnamed)} unnamed")

# Show Fukushima Line
print("\n=== OR Fukushima Line ===")
fuku = or_s[or_s['line_name'] == 'OR Fukushima Line'].sort_values('sequence')
for _, r in fuku.iterrows():
    name = r['name_en'] if r['name_en'] else '<UNNAMED>'
    print(f"  seq={int(r['sequence']):>3}  {name:<30s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  pref={r.get('prefecture','')}  muni={r.get('municipality','')}")

# Show Nishi-Harujima Main Line
print("\n=== OR Nishi-Harujima Main Line ===")
nishi = or_s[or_s['line_name'] == 'OR Nishi-Harujima Main Line']
if len(nishi) > 0:
    for _, r in nishi.sort_values('sequence').iterrows():
        name = r['name_en'] if r['name_en'] else '<UNNAMED>'
        print(f"  seq={int(r['sequence']):>3}  {name:<30s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  pref={r.get('prefecture','')}  muni={r.get('municipality','')}")
else:
    print("  NOT FOUND - checking for similar names")
    for ln in or_s['line_name'].unique():
        if 'nishi' in ln.lower() or 'harujima' in ln.lower():
            print(f"  Found: {ln}")

# Check for any unnamed OR stations
print("\n=== ALL UNNAMED OR STATIONS ===")
unnamed_or = or_s[or_s['name_en'].isna() | (or_s['name_en'] == '') | (or_s['name_en'] == 'Unnamed')]
print(f"Total unnamed: {len(unnamed_or)}")
for _, r in unnamed_or.iterrows():
    print(f"  line={r['line_name']}  seq={r['sequence']}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# Check Private for Oyodo or unnamed stations
print("\n=== PRIVATE: OYODO / UNNAMED ===")
oyodo = priv[priv['name_en'].str.contains('Oyodo', case=False, na=False)]
print(f"Oyodo matches: {len(oyodo)}")
for _, r in oyodo.iterrows():
    print(f"  line={r.get('line_name','')}  name={r['name_en']}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

unnamed_priv = priv[priv['name_en'].isna() | (priv['name_en'] == '') | (priv['name_en'] == 'Unnamed')]
print(f"\nUnnamed Private: {len(unnamed_priv)}")
for _, r in unnamed_priv.iterrows():
    print(f"  line={r.get('line_name','')}  seq={r.get('sequence','')}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# Show all Private lines and their station counts
print("\n=== ALL PRIVATE LINES ===")
for ln in sorted(priv['line_name'].unique()):
    subset = priv[priv['line_name'] == ln]
    print(f"  {ln}: {len(subset)} stations")
