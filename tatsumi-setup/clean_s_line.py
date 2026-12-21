import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Fix 1: Strip (S) tags from all S line stations
print("=== STRIPPING (S) TAGS ===")
s_mask = stations['line_code'].astype(str).str.strip() == 'S'
for idx in stations[s_mask].index:
    name = str(stations.at[idx, 'name_en'])
    if ' (S)' in name or '(S)' in name:
        clean = re.sub(r'\s*\(S\)', '', name)
        stations.at[idx, 'name_en'] = clean
        print(f"  {stations.at[idx, 'station_id']}: {name} -> {clean}")

# Fix 2: Check S31/S32 ordering — they might be reversed
print("\n=== CHECKING S31/S32 ORDER ===")
s_line = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
# Print last few stations with coordinates
for _, row in s_line.tail(5).iterrows():
    print(f"  {row['station_id']} seq{row['sequence']}: {row['name_en']} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# S31 (Kaido-cho) at (-16.94140, 158.31212) is SOUTH of S32 (Seidou-machi) at (-16.92552, 158.31162)
# The line goes south, so S32 should come BEFORE S31
# Swap their sequences
s31_idx = stations[stations['station_id'].astype(str).str.strip() == 'S31'].index
s32_idx = stations[stations['station_id'].astype(str).str.strip() == 'S32'].index
if len(s31_idx) > 0 and len(s32_idx) > 0:
    s31_seq = stations.at[s31_idx[0], 'sequence']
    s32_seq = stations.at[s32_idx[0], 'sequence']
    if s31_seq < s32_seq:
        # Swap — S32 should come first (it's more north)
        stations.at[s31_idx[0], 'sequence'] = s32_seq
        stations.at[s32_idx[0], 'sequence'] = s31_seq
        print("  SWAPPED S31/S32 (Seidou-machi now before Kaido-cho)")

# Fix 3: Renumber all S line stations sequentially
print("\n=== RENUMBERING S LINE ===")
s_indices = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence').index
for new_seq, idx in enumerate(s_indices, 1):
    old_seq = stations.at[idx, 'sequence']
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = f'S{new_seq:02d}'

# Print final S line
print("\n=== FINAL S LINE ===")
s_final = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
for _, row in s_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    lat = row.geometry.y
    lon = row.geometry.x
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:45s}  {ward:15s}  ({lat:.5f}, {lon:.5f})")

# Check spacing
print("\n=== SPACING CHECK ===")
coords = [(row.geometry.x, row.geometry.y, row['name_en']) for _, row in s_final.iterrows()]
for i in range(len(coords)-1):
    dx = coords[i+1][0] - coords[i][0]
    dy = coords[i+1][1] - coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 500:
        print(f"  TOO CLOSE: {coords[i][2]} -> {coords[i+1][2]} ({dist_m:.0f}m)")
    elif dist_m > 4000:
        print(f"  TOO FAR: {coords[i][2]} -> {coords[i+1][2]} ({dist_m:.0f}m)")

# Check for duplicates
print("\n=== DUPLICATES ===")
dups = s_final[s_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

# Also strip (Line) tags from ALL stations across all lines
print("\n=== STRIPPING ALL (Line) TAGS ===")
stripped = 0
for idx in stations.index:
    name = str(stations.at[idx, 'name_en'])
    if re.search(r'\s*\([A-Z]\)', name):
        clean = re.sub(r'\s*\([A-Z]\)', '', name)
        stations.at[idx, 'name_en'] = clean
        stripped += 1
print(f"  Stripped (Line) tags from {stripped} stations")

# Renumber all lines
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
