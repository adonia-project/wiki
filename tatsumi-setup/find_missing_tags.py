import geopandas as gpd, pandas as pd, sys, re, os
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Find Metro file
metro_path = None
for root, dirs, files in os.walk(base):
    for f in files:
        if 'metro' in f.lower() and f.endswith('.gpkg') and 'station' in f.lower():
            metro_path = os.path.join(root, f)
            break
    if metro_path:
        break

print(f"Metro file: {metro_path}")
gdf = gpd.read_file(metro_path)
print(f"Total Metro stations: {len(gdf)}")
print(f"Columns: {gdf.columns.tolist()}")

tag_pattern = re.compile(r'\([A-Z]\)')

# Find station names that appear multiple times (hubs)
name_counts = gdf['name_en'].value_counts()
hub_names = name_counts[name_counts > 1].index.tolist()
print(f"\nHub station names (appear >1 time): {len(hub_names)}")

# For each hub name, check which records have tags and which don't
print("\n=== Hub stations with MISSING tags ===")
missing_count = 0
for name in sorted(hub_names):
    records = gdf[gdf['name_en'] == name]
    tagged = records[records['name_en'].apply(lambda x: bool(tag_pattern.search(str(x))))]
    untagged = records[records['name_en'].apply(lambda x: not bool(tag_pattern.search(str(x))))]
    if len(untagged) > 0:
        missing_count += len(untagged)
        print(f"\n  {name}: {len(records)} records, {len(tagged)} tagged, {len(untagged)} untagged")
        for _, r in records.iterrows():
            has_tag = bool(tag_pattern.search(str(r['name_en'])))
            print(f"    {'TAGGED' if has_tag else 'MISSING':<7s}  {r['name_en']:<35s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

print(f"\n\nTotal missing tags: {missing_count}")

# Also check: stations that appear once but are on a line where other stations have tags
# This could indicate a stripped tag
print("\n=== Single-occurrence stations that might need tags ===")
# Get all line letters used in tags
line_letters = set()
for name in gdf['name_en']:
    m = tag_pattern.search(str(name))
    if m:
        letter = m.group(0).strip('()')
        line_letters.add(letter)
print(f"Line letters found in tags: {sorted(line_letters)}")
