import geopandas as gpd
import sys
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Remote islands that should NOT have metro stations named after them
remote_islands = {
    'Chichijima', 'Hahajima', 'Ioto', 'Nishinoshima', 'Minamitorishima',
    'Mukojima', 'Ototojima', 'Anijima', 'Meijima', 'Imotojima',
    'Minamijima', 'Okinotorishima', 'Oka', 'Iwagami', 'Mihata', 'Dogo'
}

# Fix any station that got named after a remote island
for idx, row in stations.iterrows():
    name = str(row.get('name_en', ''))
    if name in remote_islands:
        # This station should not be named after a remote island
        # Restore to a creative name
        sid = str(row.get('station_id', '')).strip()
        lc = str(row.get('line_code', '')).strip()
        # Use a creative name based on the line and position
        creative = {
            'H': ('Kifune', '貴船'),
        }
        if lc in creative:
            stations.at[idx, 'name_en'] = creative[lc][0]
            stations.at[idx, 'name_jp'] = creative[lc][1]
            print(f"  FIXED: {sid} ({lc}): {name} -> {creative[lc][0]}")

# Also check: which wards/municipalities now have their name as a station?
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

wards = gpd.read_file(wards_path)
muni = gpd.read_file(muni_gpkg)

station_names = set(str(row.get('name_en', '')).strip() for _, row in stations.iterrows())

print("\n=== WARD NAME COVERAGE ===")
for w in wards['ward'].unique():
    has = w in station_names
    print(f"  {w}: {'YES' if has else 'NO'}")

print("\n=== MUNICIPALITY NAME COVERAGE (mainland only) ===")
remote = {'Chichijima', 'Hahajima', 'Ioto', 'Nishinoshima', 'Minamitorishima',
           'Mukojima', 'Ototojima', 'Anijima', 'Meijima', 'Imotojima',
           'Minamijima', 'Okinotorishima', 'Oka', 'Iwagami', 'Mihata', 'Dogo'}
for m in muni['Name'].unique():
    if m in remote:
        continue
    has = m in station_names
    print(f"  {m}: {'YES' if has else 'NO'}")

# Check for duplicates on same line
print("\n=== DUPLICATES ON SAME LINE ===")
found = False
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        found = True
        for _, row in dups.sort_values('name_en').iterrows():
            print(f"  {lc}: {row['name_en']} ({row['station_id']})")
if not found:
    print("  None!")

# Print hub summary
print("\n=== HUB STATIONS ===")
name_lines = {}
for _, row in stations.iterrows():
    name = str(row.get('name_en', ''))
    lc = str(row.get('line_code', '')).strip()
    if name not in name_lines:
        name_lines[name] = set()
    name_lines[name].add(lc)

for name, lcs in sorted(name_lines.items()):
    if len(lcs) >= 2:
        print(f"  {name}: {', '.join(sorted(lcs))}")

print(f"\nTotal stations: {len(stations)}")
stations.to_file(path, driver='GPKG')
print("Saved")
