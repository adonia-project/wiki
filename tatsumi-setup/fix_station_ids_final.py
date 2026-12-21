import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Check current station_id vs line_code mismatches
print("=== STATION ID vs LINE CODE MISMATCHES ===")
for _, row in stations.iterrows():
    sid = str(row.get('station_id', '')).strip()
    lc = str(row.get('line_code', '')).strip()
    # Get the letter prefix of the station_id
    sid_prefix = ''
    for c in sid:
        if c.isalpha():
            sid_prefix += c
        else:
            break
    
    if sid_prefix and not sid.startswith(lc):
        print(f"  {sid} on line {lc} — prefix mismatch (starts with {sid_prefix})")

# Count how many are wrong
wrong = 0
for _, row in stations.iterrows():
    sid = str(row.get('station_id', '')).strip()
    lc = str(row.get('line_code', '')).strip()
    if not sid.startswith(lc):
        wrong += 1

print(f"\n{wrong} stations with mismatched IDs")

print("\n=== FIXING ALL STATION IDs ===")
# Renumber all stations: ID = LineCode + 2-digit sequence
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    count = len(line_indices)
    for new_seq, idx in enumerate(line_indices, 1):
        new_id = f"{lc}{new_seq:02d}"
        old_id = str(stations.at[idx, 'station_id']).strip()
        stations.at[idx, 'station_id'] = new_id
        if old_id != new_id:
            print(f"  {lc}: {old_id} -> {new_id}")

# Verify
print("\n=== VERIFICATION ===")
mismatches = 0
for _, row in stations.iterrows():
    sid = str(row.get('station_id', '')).strip()
    lc = str(row.get('line_code', '')).strip()
    if not sid.startswith(lc):
        mismatches += 1
        print(f"  STILL WRONG: {sid} on line {lc}")

if mismatches == 0:
    print("  All station IDs match their line code!")

# Check for duplicate IDs
dupes = stations[stations.duplicated(subset=['station_id'], keep=False)]
if len(dupes) > 0:
    print(f"\n  DUPLICATE IDs: {len(dupes)}")
    for _, row in dupes.sort_values('station_id').iterrows():
        print(f"    {row['station_id']} line {row['line_code']}")
else:
    print("  No duplicate IDs!")

print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
