import geopandas as gpd, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')

# Get unique prefectures and their station counts
pref_data = defaultdict(list)
for _, r in or_s.iterrows():
    pref = str(r.get('prefecture', '')).strip()
    pref_iso = str(r.get('prefecture_iso', '')).strip()
    if pref and pref != 'nan':
        pref_data[(pref, pref_iso)].append(r['name_en'])

print("=== PREFECTURES IN OR DATA ===")
for (pref, iso), stations in sorted(pref_data.items()):
    print(f"  {pref} ({iso}): {len(stations)} stations")
    if len(stations) <= 10:
        for s in stations:
            print(f"    - {s}")

# Also check which stations have 0 catchment (outside wards)
print("\n=== STATIONS WITH NO WARD (outside Okami city) ===")
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')
ward_names = set(wards['ward'].tolist())

no_ward = []
for _, r in or_s.iterrows():
    muni = str(r.get('municipality', '')).strip()
    pref = str(r.get('prefecture', '')).strip()
    if muni and muni != 'Okami':
        no_ward.append((r['name_en'], r['line_name'], muni, pref, r['prefecture_iso']))

print(f"Total stations outside Okami municipality: {len(no_ward)}")
# Group by prefecture
by_pref = defaultdict(list)
for name, line, muni, pref, iso in no_ward:
    by_pref[(pref, iso)].append((name, line, muni))

for (pref, iso), stations in sorted(by_pref.items()):
    print(f"\n  {pref} ({iso}): {len(stations)} stations")
    # Show unique municipalities
    munis = set(s[2] for s in stations)
    print(f"    Municipalities: {sorted(munis)}")
