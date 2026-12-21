import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

s_geom = lines[lines['letter code'].astype(str).str.strip() == 'S'].iloc[0].geometry
coords = list(s_geom.coords)
total_length = s_geom.length

def get_position(point):
    cumulative = 0.0
    best_pos = 0.0
    min_dist = float('inf')
    for i in range(len(coords) - 1):
        seg = LineString([coords[i], coords[i+1]])
        seg_len = seg.length
        p1, _ = nearest_points(seg, point)
        dist = point.distance(p1)
        if dist < min_dist:
            min_dist = dist
            seg_start = P(coords[i][0], coords[i][1])
            frac = seg_start.distance(p1) / seg_len if seg_len > 0 else 0
            best_pos = (cumulative + frac * seg_len) / total_length
        cumulative += seg_len
    return best_pos

def pos_to_point(pos):
    """Convert a fractional position along the line to a Point"""
    target_length = pos * total_length
    cumulative = 0.0
    for i in range(len(coords) - 1):
        seg = LineString([coords[i], coords[i+1]])
        seg_len = seg.length
        if cumulative + seg_len >= target_length:
            frac = (target_length - cumulative) / seg_len
            x = coords[i][0] + frac * (coords[i+1][0] - coords[i][0])
            y = coords[i][1] + frac * (coords[i+1][1] - coords[i][1])
            return P(x, y)
        cumulative += seg_len
    return P(coords[-1][0], coords[-1][1])

# Step 1: Rename S-New stations
print("=== RENAMING S-NEW STATIONS ===")
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'S':
        continue
    name = str(row.get('name_en', '')).strip()
    if name == 'S-New':
        pos = get_position(row.geometry)
        if pos < 0.13:
            stations.at[idx, 'name_en'] = 'Nishi-Tatara'
            stations.at[idx, 'name_jp'] = '西多羅'
            print(f"  {row['station_id']}: 'S-New' -> 'Nishi-Tatara' (pos={pos:.4f})")
        else:
            stations.at[idx, 'name_en'] = 'Imaichi-Nishi'
            stations.at[idx, 'name_jp'] = '今市西'
            print(f"  {row['station_id']}: 'S-New' -> 'Imaichi-Nishi' (pos={pos:.4f})")

# Step 2: Fix S15/S16/S17 spacing by moving station points along the S line
# These are hub stations, so we need to keep them within 300m of hub partners
# Current positions:
# S14 Tamashima Kitaguchi: pos 0.4153
# S15 Omi (S): pos 0.4266, hub with T42 Omi (156m)
# S16 Kachidoki (S): pos 0.4334, hub with I21 Kachidoki (233m), D13 Kachidoki (228m)
# S17 Byakudou-cho: pos 0.4427, hub with D12 Byakudou-cho (78m), N25 Sengakuji (57m)
# S18 Zenrin: pos 0.4521

print("\n=== SPACING FIX FOR S15/S16/S17 ===")
# Get current positions
s_stations = stations[stations['line_code'].astype(str).str.strip() == 'S'].copy()
s14_row = s_stations[s_stations['name_en'].str.strip() == 'Tamashima Kitaguchi (S)'].iloc[0]
s15_row = s_stations[s_stations['name_en'].str.strip() == 'Omi (S)'].iloc[0]
s16_row = s_stations[s_stations['name_en'].str.strip() == 'Kachidoki (S)'].iloc[0]
s17_row = s_stations[s_stations['name_en'].str.strip() == 'Byakudou-cho'].iloc[0]
s18_row = s_stations[s_stations['name_en'].str.strip() == 'Zenrin'].iloc[0]

s14_pos = get_position(s14_row.geometry)
s15_pos = get_position(s15_row.geometry)
s16_pos = get_position(s16_row.geometry)
s17_pos = get_position(s17_row.geometry)
s18_pos = get_position(s18_row.geometry)

print(f"  Current: S14={s14_pos:.4f} S15={s15_pos:.4f} S16={s16_pos:.4f} S17={s17_pos:.4f} S18={s18_pos:.4f}")

# Project hub partners onto S line to find their ideal positions
print("\n  Hub partner projections onto S line:")
# S15 hub: T42 Omi
t42 = stations[stations['name_en'].str.strip() == 'Omi']
if len(t42) > 0:
    t42 = t42.iloc[0]
    t42_proj = get_position(t42.geometry)
    print(f"    T42 Omi: pos={t42_proj:.4f} (S15 currently at {s15_pos:.4f})")

# S16 hub: I21 Kachidoki (I), D13 Kachidoki (D)
i21 = stations[(stations['name_en'].str.strip() == 'Kachidoki (I)')]
d13 = stations[(stations['name_en'].str.strip() == 'Kachidoki (D)')]
if len(i21) > 0:
    i21_proj = get_position(i21.iloc[0].geometry)
    print(f"    I21 Kachidoki (I): pos={i21_proj:.4f} (S16 currently at {s16_pos:.4f})")
if len(d13) > 0:
    d13_proj = get_position(d13.iloc[0].geometry)
    print(f"    D13 Kachidoki (D): pos={d13_proj:.4f} (S16 currently at {s16_pos:.4f})")

# S17 hub: D12 Byakudou-cho (D), N25 Sengakuji (N)
d12 = stations[(stations['name_en'].str.strip() == 'Byakudou-cho (D)')]
n25 = stations[(stations['name_en'].str.strip() == 'Sengakuji (N)')]
if len(d12) > 0:
    d12_proj = get_position(d12.iloc[0].geometry)
    print(f"    D12 Byakudou-cho (D): pos={d12_proj:.4f} (S17 currently at {s17_pos:.4f})")
if len(n25) > 0:
    n25_proj = get_position(n25.iloc[0].geometry)
    print(f"    N25 Sengakuji (N): pos={n25_proj:.4f} (S17 currently at {s17_pos:.4f})")

# Strategy: spread S15, S16, S17 evenly between S14 and S18
# Target: 4 equal gaps between S14-S15-S16-S17-S18
gap = (s18_pos - s14_pos) / 4
new_s15_pos = s14_pos + gap
new_s16_pos = s14_pos + 2 * gap
new_s17_pos = s14_pos + 3 * gap

print(f"\n  Target positions (evenly spaced):")
print(f"    S15: {new_s15_pos:.4f} (was {s15_pos:.4f})")
print(f"    S16: {new_s16_pos:.4f} (was {s16_pos:.4f})")
print(f"    S17: {new_s17_pos:.4f} (was {s17_pos:.4f})")

# Calculate new distances
# Convert positions to actual coordinates
new_s15_pt = pos_to_point(new_s15_pos)
new_s16_pt = pos_to_point(new_s16_pos)
new_s17_pt = pos_to_point(new_s17_pos)

# Check distances to hub partners
print(f"\n  Hub distance check after moving:")
if len(t42) > 0:
    d = new_s15_pt.distance(t42.geometry) * 111000
    print(f"    S15 -> T42 Omi: {d:.0f}m (was 156m)")
if len(i21) > 0:
    d = new_s16_pt.distance(i21.iloc[0].geometry) * 111000
    print(f"    S16 -> I21 Kachidoki (I): {d:.0f}m (was 233m)")
if len(d13) > 0:
    d = new_s16_pt.distance(d13.iloc[0].geometry) * 111000
    print(f"    S16 -> D13 Kachidoki (D): {d:.0f}m (was 228m)")
if len(d12) > 0:
    d = new_s17_pt.distance(d12.iloc[0].geometry) * 111000
    print(f"    S17 -> D12 Byakudou-cho (D): {d:.0f}m (was 78m)")
if len(n25) > 0:
    d = new_s17_pt.distance(n25.iloc[0].geometry) * 111000
    print(f"    S17 -> N25 Sengakuji (N): {d:.0f}m (was 57m)")

# Check new spacing
new_s14_pt = s14_row.geometry
new_s18_pt = s18_row.geometry
gaps = [
    ('S14->S15', new_s14_pt.distance(new_s15_pt) * 111000),
    ('S15->S16', new_s15_pt.distance(new_s16_pt) * 111000),
    ('S16->S17', new_s16_pt.distance(new_s17_pt) * 111000),
    ('S17->S18', new_s17_pt.distance(new_s18_pt) * 111000),
]
print(f"\n  New spacing:")
for label, d in gaps:
    status = "OK" if d >= 500 else "STILL TOO CLOSE"
    print(f"    {label}: {d:.0f}m [{status}]")

# Apply the moves if all hub distances are within 300m
all_ok = True
if len(t42) > 0 and new_s15_pt.distance(t42.geometry) * 111000 > 300:
    all_ok = False
    print(f"\n  WARNING: S15 would be >300m from T42 Omi!")
if len(i21) > 0 and new_s16_pt.distance(i21.iloc[0].geometry) * 111000 > 300:
    all_ok = False
    print(f"\n  WARNING: S16 would be >300m from I21 Kachidoki (I)!")
if len(d13) > 0 and new_s16_pt.distance(d13.iloc[0].geometry) * 111000 > 300:
    all_ok = False
    print(f"\n  WARNING: S16 would be >300m from D13 Kachidoki (D)!")
if len(d12) > 0 and new_s17_pt.distance(d12.iloc[0].geometry) * 111000 > 300:
    all_ok = False
    print(f"\n  WARNING: S17 would be >300m from D12 Byakudou-cho (D)!")
if len(n25) > 0 and new_s17_pt.distance(n25.iloc[0].geometry) * 111000 > 300:
    all_ok = False
    print(f"\n  WARNING: S17 would be >300m from N25 Sengakuji (N)!")

if all_ok:
    print("\n  All hub distances within 300m — applying moves")
    # Move the station points
    for idx, row in stations.iterrows():
        if str(row.get('line_code', '')).strip() != 'S':
            continue
        name = str(row.get('name_en', '')).strip()
        if name == 'Omi (S)':
            stations.at[idx, 'geometry'] = new_s15_pt
            print(f"    Moved S15 Omi (S) to ({new_s15_pt.y:.5f}, {new_s15_pt.x:.5f})")
        elif name == 'Kachidoki (S)':
            stations.at[idx, 'geometry'] = new_s16_pt
            print(f"    Moved S16 Kachidoki (S) to ({new_s16_pt.y:.5f}, {new_s16_pt.x:.5f})")
        elif name == 'Byakudou-cho':
            from shapely.wkt import loads
            # Only move if it doesn't have (S) tag yet — it's the untagged one
            stations.at[idx, 'geometry'] = new_s17_pt
            print(f"    Moved S17 Byakudou-cho to ({new_s17_pt.y:.5f}, {new_s17_pt.x:.5f})")
else:
    print("\n  Some hub distances exceed 300m — trying alternative spacing")
    # Try a less aggressive spread — move S15 back and S17 forward, keep S16 in place
    new_s15_pos = s14_pos + (s15_pos - s14_pos) * 1.3  # move 30% further from S14
    new_s17_pos = s17_pos + (s18_pos - s17_pos) * 0.5  # move halfway toward S18
    
    new_s15_pt = pos_to_point(new_s15_pos)
    new_s17_pt = pos_to_point(new_s17_pos)
    
    print(f"    S15: {s15_pos:.4f} -> {new_s15_pos:.4f}")
    print(f"    S17: {s17_pos:.4f} -> {new_s17_pos:.4f}")
    
    # Check distances
    ok = True
    if len(t42) > 0:
        d = new_s15_pt.distance(t42.geometry) * 111000
        print(f"    S15 -> T42 Omi: {d:.0f}m")
        if d > 300: ok = False
    if len(d12) > 0:
        d = new_s17_pt.distance(d12.iloc[0].geometry) * 111000
        print(f"    S17 -> D12 Byakudou-cho (D): {d:.0f}m")
        if d > 300: ok = False
    if len(n25) > 0:
        d = new_s17_pt.distance(n25.iloc[0].geometry) * 111000
        print(f"    S17 -> N25 Sengakuji (N): {d:.0f}m")
        if d > 300: ok = False
    
    if ok:
        print("\n  Applying alternative moves")
        for idx, row in stations.iterrows():
            if str(row.get('line_code', '')).strip() != 'S':
                continue
            name = str(row.get('name_en', '')).strip()
            if name == 'Omi (S)':
                stations.at[idx, 'geometry'] = new_s15_pt
                print(f"    Moved S15 Omi (S)")
            elif name == 'Byakudou-cho':
                stations.at[idx, 'geometry'] = new_s17_pt
                print(f"    Moved S17 Byakudou-cho")

# Step 3: Reorder all S stations by position
print("\n=== REORDERING S LINE ===")
s_stations = stations[stations['line_code'].astype(str).str.strip() == 'S'].copy()
positions = []
for idx, row in s_stations.iterrows():
    pos = get_position(row.geometry)
    positions.append((idx, row, pos))

positions.sort(key=lambda x: x[2])

for new_seq, (idx, row, pos) in enumerate(positions, 1):
    old_sid = str(row['station_id']).strip()
    new_sid = f'S{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    name = str(row.get('name_en', '')).strip()
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {name}")

# Step 4: Tag hubs with (S)
print("\n=== TAGGING S LINE HUBS ===")
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'S':
        continue
    name = str(row.get('name_en', '')).strip()
    if ' (S)' in name:
        continue
    pt = row.geometry
    ward = str(row.get('ward', '')).strip()
    is_hub = False
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'S':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            is_hub = True
            break
    if is_hub:
        new_name = f"{name} (S)"
        stations.at[idx, 'name_en'] = new_name
        print(f"  {row['station_id']}: {name} -> {new_name}")

# Print final S line
print("\n=== FINAL S LINE ===")
s_final = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
for _, row in s_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Final spacing
print(f"\n=== FINAL SPACING ===")
s_coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in s_final.iterrows()]
all_ok = True
for i in range(len(s_coords)-1):
    dx = s_coords[i+1][0] - s_coords[i][0]
    dy = s_coords[i+1][1] - s_coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 500:
        all_ok = False
        print(f"  TOO CLOSE: {s_coords[i][3]} {s_coords[i][2]} -> {s_coords[i+1][3]} {s_coords[i+1][2]} ({dist_m:.0f}m)")
    elif dist_m > 4000:
        all_ok = False
        print(f"  TOO FAR: {s_coords[i][3]} {s_coords[i][2]} -> {s_coords[i+1][3]} {s_coords[i+1][2]} ({dist_m:.0f}m)")
if all_ok:
    print("  All spacing OK (500m-4000m)")

# Duplicates
print(f"\n=== DUPLICATES ===")
dups = s_final[s_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

stations.to_file(path, driver='GPKG')
print(f"\nSaved")
