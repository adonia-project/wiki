import geopandas as gpd
import json, sys, shutil, os
sys.stdout.reconfigure(encoding='utf-8')

# Paths
gpkg_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
backup_path = gpkg_path + '.bak'
ward_json = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\ward_alloc.json'

# Backup
if not os.path.exists(backup_path):
    shutil.copy2(gpkg_path, backup_path)
    print(f"Backup created: {backup_path}")
else:
    print(f"Backup already exists: {backup_path}")

# Load ward allocation
with open(ward_json, 'r', encoding='utf-8') as f:
    ward_data = json.load(f)

# Fix Unknown wards manually based on coordinates
ward_fixes = {
    'Rokumanji': 'Higashi',
    'Oka Bancho': 'Nishi',
    'Kanaya': 'Nishi',
    'Nishi Kanaya': 'Nishi',
    'Matsubayashi': 'Sugamo',
    'Kasuga': 'Aoi',
    'Hamagawa': 'Nishi',
    'National Stadium': 'Nishi',
    'Hino': 'Sugamo',
    'Chikanada': 'Shibuya',
    'Tokushige': 'Shibuya',
    'Kasumi': 'Higashi',
    'Kitanada': 'Higashi',
    'Motojima': 'Nagata',
    'Sakuradori': 'Nagata',
    'Imamura': 'Nagata',
    'Imaichi-Meimon': 'Kita',
    'Hokuei': 'Kita',
}

# Apply fixes to ward_data
fixed_count = 0
for sid, s in ward_data.items():
    if s['ward'] == 'Unknown' and s['name_en'] in ward_fixes:
        s['ward'] = ward_fixes[s['name_en']]
        fixed_count += 1
        print(f"  Fixed: {s['name_en']} → {s['ward']}")

print(f"\nFixed {fixed_count} Unknown wards")

# Save updated JSON
with open(ward_json, 'w', encoding='utf-8') as f:
    json.dump(ward_data, f, ensure_ascii=False, indent=2)
print("Updated ward_alloc.json")

# Now update the GeoPackage
print("\nLoading GeoPackage...")
gdf = gpd.read_file(gpkg_path)
print(f"Loaded {len(gdf)} stations")
print(f"Columns: {list(gdf.columns)}")

# Normalize line_code: strip whitespace, convert Unicode Ⅰ to I
gdf['line_code'] = gdf['line_code'].astype(str).str.strip()
gdf['line_code'] = gdf['line_code'].replace('Ⅰ', 'I')
print(f"Normalized line_code (stripped whitespace, Ⅰ→I)")

# Build ward lookup by station_id
ward_lookup = {}
for sid, s in ward_data.items():
    ward_lookup[str(sid)] = s['ward']

# Add ward column
if 'ward' not in gdf.columns:
    gdf['ward'] = ''
else:
    print(f"  'ward' column already exists, updating values")

gdf['ward'] = gdf['station_id'].apply(
    lambda sid: ward_lookup.get(str(sid) if sid is not None else '', '')
)

# Also build a name-based lookup for stations that might have different IDs
name_ward = {}
for sid, s in ward_data.items():
    name_ward[s['name_en']] = s['ward']

# Fill any empty wards using name match
empty_count = (gdf['ward'] == '').sum()
if empty_count > 0:
    print(f"  {empty_count} stations with empty ward, trying name match...")
    for idx, row in gdf.iterrows():
        if gdf.at[idx, 'ward'] == '':
            name = str(row['name_en'])
            if name in name_ward:
                gdf.at[idx, 'ward'] = name_ward[name]
                print(f"    Name match: {name} → {name_ward[name]}")

# Report
ward_counts = gdf['ward'].value_counts()
print(f"\nWard distribution in GeoPackage:")
for w, c in ward_counts.items():
    print(f"  {w}: {c}")

# Write back
print(f"\nWriting updated GeoPackage...")
gdf.to_file(gpkg_path, driver='GPKG')
print(f"Done. Updated: {gpkg_path}")
