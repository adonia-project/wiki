import sys; sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# All systems at Okami Chuo
riders = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')
chuo_r = riders[riders['name'] == 'Okami Chuo']
print("=== RIDERSHIP DATA ===")
for _, r in chuo_r.iterrows():
    print(f"  system={r['system']} daily={r['daily_ridership']} line={r.get('line_name','')} ward={r.get('ward','')}")

# OR stations at Okami Chuo
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
chuo_or = or_s[or_s['name_en'] == 'Okami Chuo']
print(f"\n=== OR STATIONS ===")
for _, r in chuo_or.iterrows():
    print(f"  name={r['name_en']} line={r['line_name']} seq={r.get('sequence','')} dist={r.get('dist_from_chuo_km','')} kanji={r.get('name_jp','')}")

# Metro stations at Okami Chuo
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
chuo_m = metro[metro['name_en'].str.contains('Okami Chuo', case=False, na=False)]
print(f"\n=== METRO STATIONS ===")
for _, r in chuo_m.iterrows():
    print(f"  name={r['name_en']} line_code={r['line_code']} ward={r.get('ward','')} station_code={r.get('station_code','')} sequence={r.get('sequence','')}")

# Private stations at Okami Chuo
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
chuo_p = priv[priv['name_en'] == 'Okami Chuo']
print(f"\n=== PRIVATE STATIONS ===")
for _, r in chuo_p.iterrows():
    print(f"  name={r['name_en']} line={r['line_name']} operator={r.get('operator','')} dist={r.get('dist_along_line_km','')} kanji={r.get('name_jp','')}")

# Ward info
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')
chiyoda = wards[wards['ward'] == 'Chiyoda']
print(f"\n=== WARD INFO ===")
for _, r in chiyoda.iterrows():
    print(f"  ward={r['ward']} pop={r.get('population','')} area={r.get('area_km2','')} density={r.get('density_per_km2','')} stations={r.get('station_count','')}")

# Prefecture info
prefs = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Okaiken Prefectures 20260608.shp')
okami = prefs[prefs['Prefecture'] == 'Okami Metropolis']
print(f"\n=== PREFECTURE INFO ===")
for _, r in okami.iterrows():
    print(f"  pop={r['POPULATION']} area={r['Area_km2']} density={r['Density']}")

# Coordinates of Okami Chuo
print(f"\n=== COORDINATES ===")
if len(chuo_or) > 0:
    print(f"  OR: {chuo_or.iloc[0].geometry.x}, {chuo_or.iloc[0].geometry.y}")
if len(chuo_m) > 0:
    print(f"  Metro: {chuo_m.iloc[0].geometry.x}, {chuo_m.iloc[0].geometry.y}")
if len(chuo_p) > 0:
    print(f"  Private: {chuo_p.iloc[0].geometry.x}, {chuo_p.iloc[0].geometry.y}")
