import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Fix duplicate station_ids — give each station a unique ID
# Pattern: {line_code}{sequence:02d}
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        new_id = f"{lc}{new_seq:02d}"
        stations.at[idx, 'station_id'] = new_id
        stations.at[idx, 'sequence'] = new_seq

# Verify no duplicate station_ids
dups = stations[stations.duplicated(subset=['station_id'], keep=False)]
if len(dups) > 0:
    print(f"DUPLICATE IDs: {len(dups)}")
    for _, row in dups.sort_values('station_id').iterrows():
        print(f"  {row['station_id']} {row['name_en']} ({row['line_code']})")
else:
    print("No duplicate station IDs!")

# Verify no duplicate names on same line
found = False
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        found = True
        for _, row in dups.sort_values('name_en').iterrows():
            print(f"  DUP-NAME: {lc}: {row['name_en']} ({row['station_id']})")
if not found:
    print("No duplicate names on same line!")

# Count by line
print("\n=== STATION COUNT BY LINE ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    count = len(stations[stations['line_code'].astype(str).str.strip() == lc])
    print(f"  {lc}: {count}")

print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
