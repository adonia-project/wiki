import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

m_geom = lines[lines['letter code'].astype(str).str.strip() == 'M'].iloc[0].geometry
coords = list(m_geom.coords)
total_length = m_geom.length

# Check line endpoints
print(f"M line geometry:")
print(f"  Start: ({coords[0][1]:.5f}, {coords[0][0]:.5f})")
print(f"  End:   ({coords[-1][1]:.5f}, {coords[-1][0]:.5f})")

# Get M line stations
m_stations = stations[stations['line_code'].astype(str).str.strip() == 'M'].sort_values('sequence')
print(f"\n=== CURRENT MIYOSHI LINE (M) — {len(m_stations)} stations ===")
for _, row in m_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence']) if row['sequence'] == row['sequence'] else -1
    print(f"  {sid:6s}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check if Yuyama Chuo is at start or end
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

yuyama = m_stations[m_stations['name_en'].str.strip() == 'Yuyama Chuo']
if len(yuyama) > 0:
    yuyama = yuyama.iloc[0]
    yuyama_pos = get_position(yuyama.geometry)
    print(f"\n  Yuyama Chuo position: {yuyama_pos:.4f} (0=start, 1=end)")
    if yuyama_pos > 0.5:
        print(f"  -> Yuyama Chuo is at END, need to reverse")
    else:
        print(f"  -> Yuyama Chuo is at START, normal order")

katsura = m_stations[m_stations['name_en'].str.strip() == 'Katsura-bashi']
if len(katsura) > 0:
    katsura = katsura.iloc[0]
    katsura_pos = get_position(katsura.geometry)
    print(f"  Katsura-bashi position: {katsura_pos:.4f}")

# Hub check
print(f"\n=== M LINE HUB CHECK ===")
for idx, row in m_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    pt = row.geometry
    
    nearby = []
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'M':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            nearby.append((other_lc, other['station_id'], other['name_en'], d, other_ward))
    
    if nearby:
        has_tag = ' (M)' in name
        print(f"  {sid} seq{int(row['sequence']):2d}  {name}")
        print(f"    Ward: {ward}")
        for lc, osid, oname, d, oward in nearby:
            match = "MATCH" if oname == name or name in oname or oname in name else "MISMATCH"
            print(f"    {lc} {osid}: '{oname}' ({d:.0f}m) [{match}]")
        if has_tag:
            print(f"    -> Already has (M) tag")
        else:
            print(f"    -> NEEDS (M) TAG")
        print()

# Sort by position from Yuyama Chuo
print(f"\n=== M LINE SORTED (from Yuyama Chuo) ===")
positions = []
for idx, row in m_stations.iterrows():
    pos = get_position(row.geometry)
    if yuyama_pos > 0.5:
        pos = 1.0 - pos
    positions.append((idx, row, pos))

positions.sort(key=lambda x: x[2])

for i, (idx, row, pos) in enumerate(positions, 1):
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    print(f"  {i:2d}.  {row['station_id']:6s}  {name:50s}  {ward:15s}  pos={pos:.4f}")

# Apply new numbering
print(f"\n=== APPLYING NEW NUMBERING ===")
for new_seq, (idx, row, pos) in enumerate(positions, 1):
    old_sid = str(row['station_id']).strip()
    new_sid = f'M{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} -> {new_sid} seq{new_seq}: {row.get('name_en','')}")

# Tag hubs with (M)
print(f"\n=== TAGGING M LINE HUBS ===")
tagged = 0
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'M':
        continue
    name = str(row.get('name_en', '')).strip()
    if ' (M)' in name:
        continue
    # Check if this station is a hub
    pt = row.geometry
    ward = str(row.get('ward', '')).strip()
    is_hub = False
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'M':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            is_hub = True
            break
    if is_hub:
        new_name = f"{name} (M)"
        stations.at[idx, 'name_en'] = new_name
        tagged += 1
        print(f"  {row['station_id']}: {name} -> {new_name}")

# Print final M line
print(f"\n=== FINAL M LINE ===")
m_final = stations[stations['line_code'].astype(str).str.strip() == 'M'].sort_values('sequence')
for _, row in m_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Spacing
print(f"\n=== SPACING ===")
m_coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in m_final.iterrows()]
all_ok = True
for i in range(len(m_coords)-1):
    dx = m_coords[i+1][0] - m_coords[i][0]
    dy = m_coords[i+1][1] - m_coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 500:
        all_ok = False
        print(f"  TOO CLOSE: {m_coords[i][3]} {m_coords[i][2]} -> {m_coords[i+1][3]} {m_coords[i+1][2]} ({dist_m:.0f}m)")
    elif dist_m > 4000:
        all_ok = False
        print(f"  TOO FAR: {m_coords[i][3]} {m_coords[i][2]} -> {m_coords[i+1][3]} {m_coords[i+1][2]} ({dist_m:.0f}m)")
if all_ok:
    print("  All spacing OK (500m-4000m)")

# Duplicates
print(f"\n=== DUPLICATES ===")
dups = m_final[m_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

stations.to_file(path, driver='GPKG')
print(f"\nSaved")
