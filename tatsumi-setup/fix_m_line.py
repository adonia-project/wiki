import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Osaka metro 10-car train dimensions:
# - 20-series / 30000-series: ~20m per car
# - 10 cars x 20m = 200m train length
# - Platform needs ~200m minimum
# - At 300m station spacing: 300m between centers
#   Platform takes 200m, leaving 100m between platform ends
#   Train barely clears one platform before needing to brake for next
#   Not practical for regular metro operation

# Typical minimum spacing for 10-car metro: 500-800m
# 300m is only suitable for shorter trains (4-6 cars, ~80-120m)

print("=== 10-CAR OSAKA METRO TRAIN SPACING ANALYSIS ===")
print("  Car length: ~20m (20-series / 30000-series)")
print("  Train length: 10 x 20m = 200m")
print("  Platform length needed: ~200m")
print()
print("  At 300m station spacing:")
print("    300m between station centers")
print("    Platform takes 200m")
print("    Only 100m between platform ends")
print("    Train barely clears one platform before braking for next")
print("    NOT PRACTICAL for 10-car operation")
print()
print("  At 426m (M25/M26 Taisho/Tama Center):")
print("    226m between platform ends - tight but workable")
print()
print("  At 482m (M26/M27 Tama Center/Sozenji):")
print("    282m between platform ends - workable")
print()
print("  At 316m (M29/M30 Tokuyama Hondori/Kita-Tokuyama Hondori):")
print("    116m between platform ends - NOT PRACTICAL")
print("    -> MERGE these stations")
print()

# Remove Katsura-bashi (M44) — same coords as Okada (M43)
print("=== REMOVING KATSURA-BASHI ===")
for idx, row in stations.iterrows():
    if str(row.get('station_id', '')).strip() == 'M44' and str(row.get('line_code', '')).strip() == 'M':
        print(f"  Removing M44 '{row['name_en']}' (same coords as M43 Okada)")
        stations = stations.drop(idx)
        break
stations = stations.reset_index(drop=True)

# Merge M29 Tokuyama Hondori and M30 Kita-Tokuyama Hondori (316m apart)
# Keep Tokuyama Hondori (the original name), remove Kita-Tokuyama Hondori
print("\n=== MERGING TOKUYAMA HONDORI STATIONS ===")
to_remove = None
keep_idx = None
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'M':
        continue
    name = str(row.get('name_en', '')).strip()
    if name == 'Tokuyama Hondori (M)':
        keep_idx = idx
        print(f"  KEEP: {row['station_id']} '{name}' ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
    elif name == 'Kita-Tokuyama Hondori (M)':
        to_remove = idx
        print(f"  REMOVE: {row['station_id']} '{name}' ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

if to_remove is not None and keep_idx is not None:
    stations = stations.drop(to_remove)
    stations = stations.reset_index(drop=True)
    print("  Merged.")

# Renumber M line
print("\n=== RENUMBERING M LINE ===")
m_indices = stations[stations['line_code'].astype(str).str.strip() == 'M'].sort_values('sequence').index
for new_seq, idx in enumerate(m_indices, 1):
    old_sid = str(stations.at[idx, 'station_id']).strip()
    new_sid = f'M{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {stations.at[idx, 'name_en']}")

# Print final M line
print(f"\n=== FINAL M LINE ===")
m_final = stations[stations['line_code'].astype(str).str.strip() == 'M'].sort_values('sequence')
for _, row in m_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward}")

# Final spacing check
print(f"\n=== SPACING ===")
m_coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in m_final.iterrows()]
for i in range(len(m_coords)-1):
    dx = m_coords[i+1][0] - m_coords[i][0]
    dy = m_coords[i+1][1] - m_coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 500:
        gap = dist_m - 200  # space between platform ends
        print(f"  CLOSE: {m_coords[i][3]} {m_coords[i][2]} -> {m_coords[i+1][3]} {m_coords[i+1][2]} ({dist_m:.0f}m, {gap:.0f}m between platforms)")

print(f"\nTotal M line: {len(m_final)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
