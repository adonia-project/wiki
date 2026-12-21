import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

print("=== FIXING N LINE ===")

# 1. Merge N16/N17 Tokushige -> keep N17 "Tokushige (N)", remove N16
to_remove = []
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'N':
        continue
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    if sid == 'N16' and name == 'Tokushige':
        to_remove.append(idx)
        print(f"  REMOVE: N16 'Tokushige' (merged into N17 'Tokushige (N)')")

# 2. Merge N22/N23 -> keep N23 "Takagawa", tag it (N), remove N22 "Sazanka (N)"
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'N':
        continue
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    if sid == 'N22' and name == 'Sazanka (N)':
        to_remove.append(idx)
        print(f"  REMOVE: N22 'Sazanka (N)' (merged into N23 'Takagawa')")
    elif sid == 'N23' and name == 'Takagawa':
        stations.at[idx, 'name_en'] = 'Takagawa (N)'
        print(f"  TAG: N23 'Takagawa' -> 'Takagawa (N)'")

# 3. Merge N38/N39 -> keep N38 "Komorebi-machi", remove N39 "Kashi-gawa"
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'N':
        continue
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    if sid == 'N39' and name == 'Kashi-gawa':
        to_remove.append(idx)
        print(f"  REMOVE: N39 'Kashi-gawa' (merged into N38 'Komorebi-machi')")

# 4. Remove N40 "Kashi (N)" — orphan
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'N':
        continue
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    if sid == 'N40' and name == 'Kashi (N)':
        to_remove.append(idx)
        print(f"  REMOVE: N40 'Kashi (N)' (orphan)")

# 5. N25 "National Diet of Okaiken" -> rename to "Minami-Sasame"
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'N':
        continue
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    if sid == 'N25' and name == 'National Diet of Okaiken':
        stations.at[idx, 'name_en'] = 'Minami-Sasame (N)'
        print(f"  RENAME: N25 'National Diet of Okaiken' -> 'Minami-Sasame (N)'")

# Tag remaining hub stations with (N)
print("\n=== TAGGING N LINE HUBS ===")
hub_sids = ['N07', 'N09', 'N14', 'N18', 'N21', 'N29']
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'N':
        continue
    if idx in to_remove:
        continue
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    if sid in hub_sids and ' (N)' not in name:
        new_name = f"{name} (N)"
        stations.at[idx, 'name_en'] = new_name
        print(f"  {sid}: {name} -> {new_name}")

# Remove merged stations
stations = stations.drop(to_remove).reset_index(drop=True)
print(f"\n  Removed {len(to_remove)} stations")

# Renumber N line
print("\n=== RENUMBERING N LINE ===")
n_indices = stations[stations['line_code'].astype(str).str.strip() == 'N'].sort_values('sequence').index
for new_seq, idx in enumerate(n_indices, 1):
    old_sid = str(stations.at[idx, 'station_id']).strip()
    new_sid = f'N{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {stations.at[idx, 'name_en']}")

# Print final N line
print(f"\n=== FINAL N LINE ===")
n_final = stations[stations['line_code'].astype(str).str.strip() == 'N'].sort_values('sequence')
for _, row in n_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Duplicates
print(f"\n=== DUPLICATES ===")
dups = n_final[n_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

print(f"\nTotal N line: {len(n_final)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
