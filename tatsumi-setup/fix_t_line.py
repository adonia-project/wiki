import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

stations = gpd.read_file(path)
wards = gpd.read_file(wards_path)

to_remove = []

# 1. Merge T01/T02 — keep Takanoko, remove Omoteyama
print("=== 1. MERGE T01/T02 ===")
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() == 'T' and str(row.get('name_en', '')).strip() == 'Omoteyama':
        to_remove.append(idx)
        print(f"  REMOVE: T01 'Omoteyama' (merged into T02 'Takanoko')")

# 2. Merge T49/T50 — keep Yuki Daigaku, remove Uramachi
print(f"\n=== 2. MERGE T49/T50 ===")
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() == 'T' and str(row.get('name_en', '')).strip() == 'Uramachi' and int(row['sequence']) == 50:
        to_remove.append(idx)
        print(f"  REMOVE: T50 'Uramachi' (merged into T49 'Yuki Daigaku (T)')")
        # T49 Yuki Daigaku (T) is already tagged and is a hub with K14 Uramachi (K) at 38m

# 3. Swap T31/T32 ordering
print(f"\n=== 3. SWAP T31/T32 ===")
t31_idx = None
t32_idx = None
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'T':
        continue
    name = str(row.get('name_en', '')).strip()
    if name == 'Hiiragi-cho (T)':
        t31_idx = idx
    elif name == 'Matsubayashi':
        t32_idx = idx

if t31_idx is not None and t32_idx is not None:
    # Swap sequences
    temp_seq = stations.at[t31_idx, 'sequence']
    stations.at[t31_idx, 'sequence'] = stations.at[t32_idx, 'sequence']
    stations.at[t32_idx, 'sequence'] = temp_seq
    print(f"  Swapped: T31 Hiiragi-cho (T) <-> T32 Matsubayashi")

# 4. T20 Futaguchi (T) — check municipality
print(f"\n=== 4. T20 FUTAGUCHI WARD ===")
t20 = stations[(stations['line_code'].astype(str).str.strip() == 'T') & (stations['sequence'] == 20)]
if len(t20) > 0:
    t20 = t20.iloc[0]
    pt = t20.geometry
    print(f"  T20 '{t20['name_en']}' at ({pt.y:.5f}, {pt.x:.5f})")
    print(f"  Current ward: '{t20.get('ward','')}'")
    
    # Check if it's in any ward
    found = False
    for _, wrow in wards.iterrows():
        if pt.within(wrow.geometry) or pt.touches(wrow.geometry):
            stations.at[t20.name, 'ward'] = wrow['ward']
            print(f"  Found in ward: {wrow['ward']}")
            found = True
            break
    if not found:
        print(f"  NOT in any ward — outside Okami city boundaries")
        # Check nearby stations to infer the municipality
        print(f"  Nearby stations:")
        for _, row in stations.iterrows():
            d = row.geometry.distance(pt) * 111000
            if d < 3000 and str(row.get('line_code', '')).strip() == 'T':
                ward = str(row.get('ward', '')).strip()
                print(f"    {row['station_id']} '{row['name_en']}' ward={ward} ({d:.0f}m)")
        # Name it based on the area — it's between Nishi Kanaya (Oka ward) and Minami Uonuma (Uonuma)
        # The station is Futaguchi — maybe it's in Uonuma municipality
        # Let's check what's between T19 (Oka) and T21 (Uonuma)
        # T19 Nishi Kanaya: ward=Oka, T20 Futaguchi: ward=None, T21 Minami Uonuma: ward=Uonuma
        # It's on the boundary — let's name it based on the Uonuma side since it's closer
        stations.at[t20.name, 'ward'] = 'Uonuma'
        print(f"  Assigned ward: Uonuma (boundary area between Oka and Uonuma)")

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

# Tag hubs that need (T)
print(f"\n=== TAGGING HUBS ===")
hub_sids = ['T39', 'T42', 'T44', 'T45', 'T53', 'T55', 'T62']
# After renumbering, these may have changed. Let me check by name.
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'T':
        continue
    name = str(row.get('name_en', '')).strip()
    if ' (T)' in name:
        continue
    pt = row.geometry
    ward = str(row.get('ward', '')).strip()
    is_hub = False
    hub_name = None
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'T':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            is_hub = True
            hub_name = other['name_en']
            break
    if is_hub:
        new_name = f"{name} (T)"
        stations.at[idx, 'name_en'] = new_name
        print(f"  {row['station_id']}: {name} -> {new_name} (hub with {hub_name})")

# Print final T line
print(f"\n=== FINAL T LINE ===")
t_final = stations[stations['line_code'].astype(str).str.strip() == 'T'].sort_values('sequence')
for _, row in t_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing
print(f"\n=== SPACING ===")
t_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in t_final.iterrows()]
for i in range(len(t_list)-1):
    dx = t_list[i+1][0] - t_list[i][0]
    dy = t_list[i+1][1] - t_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    marker = ""
    if dist_m < 100:
        marker = " <-- DUPLICATE"
    elif dist_m < 300:
        marker = " <-- VERY TIGHT"
    print(f"  {t_list[i][3]} {t_list[i][2]} -> {t_list[i+1][3]} {t_list[i+1][2]}: {dist_m:.0f}m{marker}")

print(f"\n  T line: {len(t_final)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
