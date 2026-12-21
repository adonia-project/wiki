import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Define merges: (keep_seq, remove_seq, keep_name)
merges = [
    (17, 16, "Higashi Sanno"),   # keep Higashi Sanno (hub with H), remove Dori-machi
    (22, 23, "Aoyama"),           # keep first Aoyama, remove duplicate
    (25, 24, "City Hall"),        # keep City Hall (hub with C), remove Rakuan-cho
    (27, 28, "Shiba Park"),       # keep Shiba Park (hub with D), remove Akatsuki-cho
    (32, 33, "Takagawa"),         # keep Takagawa, remove first Takagawa (G)
    (32, 34, "Takagawa"),         # keep Takagawa, remove second Takagawa (G)
    (39, 40, "Tobe Museum"),      # keep Tobe Museum, remove Tobe
]

print("=== MERGING G LINE STATIONS ===")
to_remove = []

for keep_seq, remove_seq, keep_name in merges:
    g_mask = stations['line_code'].astype(str).str.strip() == 'G'
    
    keep_row = stations[g_mask & (stations['sequence'] == keep_seq)]
    remove_row = stations[g_mask & (stations['sequence'] == remove_seq)]
    
    if len(keep_row) == 0 or len(remove_row) == 0:
        print(f"  SKIP: seq{keep_seq} or seq{remove_seq} not found")
        continue
    
    keep_idx = keep_row.index[0]
    remove_idx = remove_row.index[0]
    
    # Update the kept station name
    stations.at[keep_idx, 'name_en'] = keep_name
    # Clean up (G) tag if present
    if ' (G)' in keep_name:
        stations.at[keep_idx, 'name_en'] = keep_name.replace(' (G)', '')
    
    remove_name = str(remove_row.iloc[0].get('name_en', ''))
    to_remove.append(remove_idx)
    print(f"  KEEP: seq{keep_seq} '{keep_name}' / REMOVE: seq{remove_seq} '{remove_name}'")

# Remove the duplicates
stations = stations.drop(to_remove).reset_index(drop=True)
print(f"\nRemoved {len(to_remove)} stations")

# Renumber G line
print("\n=== RENUMBERING G LINE ===")
g_indices = stations[stations['line_code'].astype(str).str.strip() == 'G'].sort_values('sequence').index
for new_seq, idx in enumerate(g_indices, 1):
    old_seq = stations.at[idx, 'sequence']
    old_sid = str(stations.at[idx, 'station_id']).strip()
    new_sid = f'G{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} seq{int(old_seq)} -> {new_sid} seq{new_seq}: {stations.at[idx, 'name_en']}")

# Print final G line
print("\n=== FINAL G LINE ===")
g_final = stations[stations['line_code'].astype(str).str.strip() == 'G'].sort_values('sequence')
for _, row in g_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    lat = row.geometry.y
    lon = row.geometry.x
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:45s}  {ward:15s}  ({lat:.5f}, {lon:.5f})")

# Check spacing
print("\n=== SPACING ===")
coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in g_final.iterrows()]
all_ok = True
for i in range(len(coords)-1):
    dx = coords[i+1][0] - coords[i][0]
    dy = coords[i+1][1] - coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 500:
        all_ok = False
        print(f"  TOO CLOSE: {coords[i][3]} {coords[i][2]} -> {coords[i+1][3]} {coords[i+1][2]} ({dist_m:.0f}m)")
    elif dist_m > 4000:
        all_ok = False
        print(f"  TOO FAR: {coords[i][3]} {coords[i][2]} -> {coords[i+1][3]} {coords[i+1][2]} ({dist_m:.0f}m)")
if all_ok:
    print("  All spacing OK (500m-4000m)")

# Check duplicates
print("\n=== DUPLICATES ===")
dups = g_final[g_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

# Renumber all other lines too
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    if lc == 'G':
        continue
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
