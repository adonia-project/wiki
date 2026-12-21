import geopandas as gpd, sys, re
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')

# Find all airport stations
print("=== AIRPORT STATIONS ===")
for label, gdf in [('Metro', metro), ('Private', priv), ('OR', or_s)]:
    for _, r in gdf.iterrows():
        name = str(r.get('name_en', '')).lower()
        if 'airport' in name or 'hirao' in name or 'tobu' in name and 'airport' in name:
            line = r.get('line_code', r.get('line_name', ''))
            print(f"  {label}  line={line}  name={r['name_en']}  pref={r.get('prefecture', 'N/A')}  muni={r.get('municipality', 'N/A')}")

# Check OR Tokuyama Hirao Airport Line
print("\n=== OR Tokuyama Hirao Airport Line ===")
hirao = or_s[or_s['line_name'] == 'OR Tokuyama Hirao Airport Line']
for _, r in hirao.sort_values('sequence').iterrows():
    print(f"  seq={int(r['sequence'])}  {r['name_en']}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  pref={r.get('prefecture','')}")

# Check OR Okami-Tobu Line
print("\n=== OR Okami-Tobu Line ===")
tobu = or_s[or_s['line_name'] == 'OR Okami-Tobu Line']
for _, r in tobu.sort_values('sequence').iterrows():
    print(f"  seq={int(r['sequence'])}  {r['name_en']}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  pref={r.get('prefecture','')}")

# Check Private railways for airport stations
print("\n=== Private railway lines with airport stations ===")
for _, r in priv.iterrows():
    name = str(r.get('name_en', '')).lower()
    if 'airport' in name or 'tobu' in name:
        line = r.get('line_name', r.get('line_code', ''))
        print(f"  line={line}  name={r['name_en']}  seq={r.get('sequence','')}")

# Show all unique private railway line names
print("\n=== All Private Railway lines ===")
for ln in sorted(priv['line_name'].unique()):
    count = len(priv[priv['line_name'] == ln])
    print(f"  {ln}: {count} stations")
