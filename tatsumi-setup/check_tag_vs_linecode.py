import geopandas as gpd, pandas as pd, sys, re, os
sys.stdout.reconfigure(encoding='utf-8')

metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
gdf = gpd.read_file(metro_path)

tag_pattern = re.compile(r'\(([A-Z])\)')

# Check each station: does the tag match the line_code?
print("=== Stations where tag doesn't match line_code ===")
mismatches = 0
no_tag = 0
for _, r in gdf.iterrows():
    name = str(r['name_en'])
    line_code = str(r['line_code'])
    m = tag_pattern.search(name)
    if m:
        tag_letter = m.group(1)
        if tag_letter != line_code:
            mismatches += 1
            print(f"  MISMATCH: {name:<35s}  tag={tag_letter}  line_code={line_code}")
    else:
        no_tag += 1

print(f"\nTotal: {mismatches} mismatches, {no_tag} stations without tags")

# Now check: strip tags and find duplicates (hubs missing tags)
print("\n=== Hub stations (same base name on multiple lines) ===")
gdf['base_name'] = gdf['name_en'].apply(lambda x: tag_pattern.sub('', str(x)).strip() if pd.notna(x) else x)
base_counts = gdf['base_name'].value_counts()
hub_bases = base_counts[base_counts > 1].index.tolist()

for base in sorted(hub_bases):
    records = gdf[gdf['base_name'] == base]
    tagged = records[records['name_en'].apply(lambda x: bool(tag_pattern.search(str(x))))]
    untagged = records[records['name_en'].apply(lambda x: not bool(tag_pattern.search(str(x))) if pd.notna(x) else True)]
    if len(untagged) > 0:
        print(f"\n  {base}: {len(records)} records, {len(tagged)} tagged, {len(untagged)} MISSING")
        for _, r in records.iterrows():
            has_tag = bool(tag_pattern.search(str(r['name_en'])))
            print(f"    {'OK' if has_tag else 'MISS':<4s}  {r['name_en']:<35s}  line_code={r['line_code']}  seq={r['sequence']}")
