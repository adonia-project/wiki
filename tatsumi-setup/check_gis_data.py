import sys, math
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Private stations — has dist_along_line_km
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')

print("=== PRIVATE LINES — dist_along_line_km ===\n")
for line in sorted([str(l) if l else '' for l in priv['line_name'].unique()]):
    sub = priv[priv['line_name'] == line].sort_values('dist_along_line_km')
    if len(sub) == 0:
        continue
    first = str(sub.iloc[0].get('name_en', '')).strip()
    last = str(sub.iloc[-1].get('name_en', '')).strip()
    max_km = sub['dist_along_line_km'].max() if 'dist_along_line_km' in sub.columns else 0
    print(f"  {line:<40s} {len(sub):>3d} stations  {first:<20s} -> {last:<20s}  {max_km:.1f} km")

# OR stations — check if there's dist_along_line_km
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
print(f"\n=== OR STATIONS — columns ===")
print(f"  Columns: {list(or_s.columns)}")
print(f"  Has dist_along_line_km: {'dist_along_line_km' in or_s.columns}")

# Wards
print(f"\n=== WARD DATA ===")
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')
print(f"  Columns: {list(wards.columns)}")
print(f"  Wards: {len(wards)}")
if 'name' in wards.columns:
    for _, w in wards.iterrows():
        print(f"    {w['name']}")
elif 'ward' in wards.columns:
    for _, w in wards.iterrows():
        print(f"    {w['ward']}")

# Metro stations — check columns
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
print(f"\n=== METRO STATIONS — columns ===")
print(f"  Columns: {list(metro.columns)}")
print(f"  Stations: {len(metro)}")

# Check for hub/district info in metro
if 'ward' in metro.columns:
    print(f"\n  Metro stations by ward:")
    for ward in sorted(metro['ward'].dropna().unique()):
        count = len(metro[metro['ward'] == ward])
        print(f"    {ward}: {count} stations")

# Private stations by ward
print(f"\n=== PRIVATE STATIONS BY WARD ===")
if 'ward' in priv.columns:
    for ward in sorted(priv['ward'].dropna().unique()):
        count = len(priv[priv['ward'] == ward])
        print(f"    {ward}: {count} stations")

# OR stations by municipality (within Okami)
or_okami = or_s[or_s['municipality'] == 'Okami']
print(f"\n=== OR STATIONS IN OKAMI CITY ===")
print(f"  Total: {len(or_okami)}")
for line in sorted(or_okami['line_name'].unique()):
    sub = or_okami[or_okami['line_name'] == line]
    print(f"    {line}: {len(sub)} stations")

# Key hubs cross-reference
print(f"\n=== HUB STATIONS (all systems) ===")
print(f"\n  OR hubs in Okami:")
or_hubs = or_okami[or_okami['is_hub'] == True]
for _, s in or_hubs.iterrows():
    name = str(s['name_en']).strip()
    line = str(s['line_name']).strip()
    shink = 'SHINK' if s.get('shinkansen_interchange', '') else ''
    metro = str(s.get('metro_interchange', '')).strip()[:40] if s.get('metro_interchange') else ''
    print(f"    {name:<25s} {line:<25s} {shink} {metro}")

print(f"\n  Private hubs:")
priv_hubs = priv[priv['is_hub'] == True]
for _, s in priv_hubs.iterrows():
    name = str(s['name_en']).strip()
    line = str(s['line_name']).strip()
    ward = str(s.get('ward', '')).strip()
    or_int = str(s.get('or_interchange', '')).strip()[:30] if s.get('or_interchange') else ''
    print(f"    {name:<25s} {line:<25s} ward={ward:<15s} OR={or_int}")
