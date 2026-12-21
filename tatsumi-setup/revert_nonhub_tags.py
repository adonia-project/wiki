import sqlite3, sys, re, geopandas as gpd, pandas as pd
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
tbl = '00_OKAMI METRO STATIOND'

# Load data to find hubs
gdf = gpd.read_file(path)
tag_pattern = re.compile(r'\s*\([A-Z]\)$')

# Get base name (strip tag)
gdf['base_name'] = gdf['name_en'].apply(lambda x: tag_pattern.sub('', str(x)).strip() if pd.notna(x) else x)

# Find hub names: base name appears on 2+ different line_codes
hub_names = gdf.groupby('base_name')['line_code'].nunique()
hub_names = hub_names[hub_names >= 2].index.tolist()
print(f"Hub station names (2+ lines): {len(hub_names)}")

# Connect to DB
conn = sqlite3.connect(path)
cur = conn.cursor()

# Drop triggers
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'rtree_%'")
triggers = cur.fetchall()
trigger_sqls = {}
for t_name, t_sql in triggers:
    trigger_sqls[t_name] = t_sql
    cur.execute(f'DROP TRIGGER IF EXISTS "{t_name}"')

# For each station: if it's a hub, keep tag. If not, strip tag.
reverted = 0
kept = 0
for _, r in gdf.iterrows():
    base = r['base_name']
    name = str(r['name_en'])
    line_code = str(r['line_code'])
    
    if base in hub_names:
        # Hub: ensure it has the tag
        expected = f"{base} ({line_code})"
        if name != expected:
            cur.execute(f'UPDATE "{tbl}" SET name_en = ? WHERE rowid = ?', (expected, r.name + 1))
            kept += 1
    else:
        # Non-hub: strip the tag
        clean = tag_pattern.sub('', name).strip()
        if clean != name:
            cur.execute(f'UPDATE "{tbl}" SET name_en = ? WHERE rowid = ?', (clean, r.name + 1))
            reverted += 1

# Recreate triggers
for t_name, t_sql in trigger_sqls.items():
    cur.execute(t_sql)

conn.commit()
conn.close()
print(f"Kept tags on {kept} hub stations")
print(f"Reverted {reverted} non-hub stations to no tag")
