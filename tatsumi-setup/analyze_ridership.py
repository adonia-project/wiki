import geopandas as gpd, sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
ridership = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

# Check if Tatsumi (A line) is in the ridership data
tatsumi_matches = ridership[ridership['name'].str.contains('Tatsumi', case=False, na=False)]
print(f"Tatsumi in ridership: {len(tatsumi_matches)} rows")
for _, r in tatsumi_matches.iterrows():
    print(f"  name={r['name']} system={r['system']} ridership={r['daily_ridership']}")

# Check for duplicate names across systems
name_sys = defaultdict(list)
for _, r in ridership.iterrows():
    name_sys[r['name']].append(r['system'])

print(f"\nStations with same name across systems:")
for name, syss in sorted(name_sys.items()):
    if len(syss) > 1:
        print(f"  {name}: {syss}")

# Check: is the model keyed by (name, system) or just by name?
print(f"\nTotal unique names: {len(name_sys)}")
print(f"Total rows: {len(ridership)}")

# Check if there are duplicate (name, system) pairs
name_sys_count = defaultdict(int)
for _, r in ridership.iterrows():
    name_sys_count[(r['name'], r['system'])] += 1

dups = [(k, v) for k, v in name_sys_count.items() if v > 1]
print(f"\nDuplicate (name, system) pairs: {len(dups)}")
for (name, sys_name), count in sorted(dups):
    print(f"  ({name}, {sys_name}): {count} rows")

# Check total ridership by system vs wiki numbers
print(f"\n=== RIDERSHIP TOTALS ===")
print(f"Metro: {ridership[ridership['system']=='Metro']['daily_ridership'].sum():,.0f} (wiki says 4,980,000)")
print(f"Private: {ridership[ridership['system']=='Private']['daily_ridership'].sum():,.0f}")
print(f"OR: {ridership[ridership['system']=='OR']['daily_ridership'].sum():,.0f}")
print(f"Total: {ridership['daily_ridership'].sum():,.0f}")

# The model seems to assign ridership per station entry (not per unique station)
# Metro has 333 rows but only 412 stations - some might be merged hubs
# Let me check how many unique geometries there are
unique_geoms = set()
for _, r in ridership.iterrows():
    unique_geoms.add((round(r.geometry.x, 4), round(r.geometry.y, 4)))
print(f"\nUnique geometries: {len(unique_geoms)}")
print(f"Total rows: {len(ridership)}")
