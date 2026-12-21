import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# T38-T44 tight section analysis:
# T38 Kusanaga (T)  — hub with I19 Kusanaga (I) at 5m → KEEP
# T39 Gokuraku-cho (T) — 174m from S18 Omi (S), loose → MERGE into T40
# T40 Rinjou-cho (T) — 1m from S18 Omi (S), real hub → KEEP, rename to Omi (T)
# T41 Omi (T) — 156m from S18 Omi (S), loose → MERGE into T40
# T42 Nagisa-cho (T) — hub with D14 Nagisa-Cho (D) at 8m → KEEP
# T43 Shiraishi (T) — 207m from A11 Tomita (A), loose → MERGE into T44
# T44 Tomita (T) — hub with A11 Tomita (A) at 7m → KEEP

to_remove = []

print("=== MERGING TIGHT SECTION ===")

# Merge T39 Gokuraku-cho into T40 Rinjou-cho
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() == 'T' and str(row.get('name_en', '')).strip() == 'Gokuraku-cho (T)':
        to_remove.append(idx)
        print(f"  REMOVE: T39 'Gokuraku-cho (T)' -> merged into T40")

# Merge T41 Omi into T40
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() == 'T' and str(row.get('name_en', '')).strip() == 'Omi (T)':
        to_remove.append(idx)
        print(f"  REMOVE: T41 'Omi (T)' -> merged into T40")

# Rename T40 Rinjou-cho (T) to Omi (T) — matches S18 Omi (S) at same location
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() == 'T' and str(row.get('name_en', '')).strip() == 'Rinjou-cho (T)':
        stations.at[idx, 'name_en'] = 'Omi (T)'
        stations.at[idx, 'name_jp'] = '近江'
        print(f"  RENAME: T40 'Rinjou-cho (T)' -> 'Omi (T)' (matches S18 Omi (S) at 1m)")

# Merge T43 Shiraishi into T44 Tomita
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() == 'T' and str(row.get('name_en', '')).strip() == 'Shiraishi (T)':
        to_remove.append(idx)
        print(f"  REMOVE: T43 'Shiraishi (T)' -> merged into T44 Tomita (T)")

# Remove merged stations
stations = stations.drop(to_remove).reset_index(drop=True)
print(f"\n  Removed {len(to_remove)} stations")

# Renumber T line
print(f"\n=== RENUMBERING T LINE ===")
t_indices = stations[stations['line_code'].astype(str).str.strip() == 'T'].sort_values('sequence').index
for new_seq, idx in enumerate(t_indices, 1):
    old_sid = str(stations.at[idx, 'station_id']).strip()
    new_sid = f'T{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {stations.at[idx, 'name_en']}")

# Print T line around the merged section
print(f"\n=== T LINE AROUND MERGED SECTION ===")
t_final = stations[stations['line_code'].astype(str).str.strip() == 'T'].sort_values('sequence')
for _, row in t_final.iterrows():
    seq = int(row['sequence'])
    if 35 <= seq <= 42:
        print(f"  {row['station_id']} seq{seq:2d}  {row['name_en']:50s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing around merged section
print(f"\n=== SPACING AROUND MERGED SECTION ===")
t_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in t_final.iterrows() if 35 <= int(row['sequence']) <= 42]
for i in range(len(t_list)-1):
    dx = t_list[i+1][0] - t_list[i][0]
    dy = t_list[i+1][1] - t_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {t_list[i][3]} {t_list[i][2]} -> {t_list[i+1][3]} {t_list[i+1][2]}: {dist_m:.0f}m")

# Full spacing
print(f"\n=== FULL SPACING ===")
t_all = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in t_final.iterrows()]
for i in range(len(t_all)-1):
    dx = t_all[i+1][0] - t_all[i][0]
    dy = t_all[i+1][1] - t_all[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    marker = ""
    if dist_m < 200:
        marker = " <-- VERY TIGHT"
    elif dist_m < 300:
        marker = " <-- tight"
    elif dist_m > 4000:
        marker = " <-- TOO FAR"
    if marker:
        print(f"  {t_all[i][3]} {t_all[i][2]} -> {t_all[i+1][3]} {t_all[i+1][2]}: {dist_m:.0f}m{marker}")

print(f"\n  T line: {len(t_final)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
