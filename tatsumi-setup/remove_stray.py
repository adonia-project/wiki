import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Remove S32 (Shigetada duplicate — no ward, same coords as S16)
print("=== REMOVING STRAY DUPLICATE ===")
s32_mask = stations['line_code'].astype(str).str.strip() == 'S'
s32_mask = s32_mask & (stations['name_en'].astype(str).str.strip() == 'Shigetada')
s32_mask = s32_mask & (stations['ward'].astype(str).str.strip() == 'None')
s32_mask = s32_mask | (stations['ward'].astype(str).str.strip() == '')

# Actually, let me find it by checking for null/None ward and name Shigetada on S line
to_remove = []
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'S':
        continue
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    if name == 'Shigetada' and (ward == 'None' or ward == '' or ward == 'nan'):
        to_remove.append(idx)
        print(f"  REMOVING: {row['station_id']} {name} ward={ward} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

if to_remove:
    stations = stations.drop(to_remove).reset_index(drop=True)
    print(f"  Removed {len(to_remove)} stray station(s)")
else:
    print("  No stray found by ward check — trying by sequence")
    # Find any S line station with NaN sequence
    for idx, row in stations.iterrows():
        if str(row.get('line_code', '')).strip() != 'S':
            continue
        seq = row.get('sequence')
        if seq != seq:  # NaN check
            name = str(row.get('name_en', '')).strip()
            to_remove.append(idx)
            print(f"  REMOVING: {row['station_id']} {name} seq=NaN ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
    if to_remove:
        stations = stations.drop(to_remove).reset_index(drop=True)
        print(f"  Removed {len(to_remove)} stray station(s)")

# Renumber S line
print("\n=== RENUMBERING S LINE ===")
s_indices = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence').index
for new_seq, idx in enumerate(s_indices, 1):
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
print("\n=== SPACING ===")
coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in s_final.iterrows()]
for i in range(len(coords)-1):
    dx = coords[i+1][0] - coords[i][0]
    dy = coords[i+1][1] - coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    status = "OK" if 500 <= dist_m <= 4000 else ("TOO CLOSE" if dist_m < 500 else "TOO FAR")
    if status != "OK":
        print(f"  {status}: {coords[i][3]} {coords[i][2]} -> {coords[i+1][3]} {coords[i+1][2]} ({dist_m:.0f}m)")

# Check duplicates
print("\n=== DUPLICATES ===")
dups = s_final[s_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

# Renumber all lines
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
