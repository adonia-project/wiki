import geopandas as gpd, pandas as pd, sys, re
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
gdf = gpd.read_file(path)

tag_pattern = re.compile(r'\s*\([A-Z]\)$')
gdf['base_name'] = gdf['name_en'].apply(lambda x: tag_pattern.sub('', str(x)).strip() if pd.notna(x) else x)

# Find hubs: base name on 2+ lines
base_lines = gdf.groupby('base_name')['line_code'].nunique()
hub_bases = base_lines[base_lines >= 2].index.tolist()
print(f"Hub base names: {len(hub_bases)}")

# Check each hub
for base in sorted(hub_bases):
    records = gdf[gdf['base_name'] == base]
    tagged = records[records['name_en'].apply(lambda x: bool(re.search(r'\([A-Z]\)', str(x))) if pd.notna(x) else False)]
    untagged = records[records['name_en'].apply(lambda x: not bool(re.search(r'\([A-Z]\)', str(x))) if pd.notna(x) else True)]
    status = "OK" if len(untagged) == 0 else f"MISSING {len(untagged)}"
    print(f"  {status:<10s}  {base} ({len(records)} lines: {sorted(records['line_code'].tolist())})")
    if len(untagged) > 0:
        for _, r in untagged.iterrows():
            print(f"    -> {r['name_en']}  line={r['line_code']}")
