import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)
wards = gpd.read_file(wards_path)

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

# Get all S stations
s_stations = stations[stations['line_code'].astype(str).str.strip() == 'S'].copy()

# Step 1: Assign wards to orphaned stations (S32, S33, S34)
print("=== STEP 1: ASSIGN WARDS TO ORPHANS ===")
for idx, row in s_stations.iterrows():
    ward = str(row.get('ward', '')).strip()
    if ward in ('None', '', 'nan'):
        pt = row.geometry
        for _, wrow in wards.iterrows():
            if pt.within(wrow.geometry) or pt.touches(wrow.geometry):
                stations.at[idx, 'ward'] = wrow['ward']
                print(f"  {row['station_id']} '{row['name_en']}': ward -> {wrow['ward']}")
                break

# Step 2: Check hub status of orphaned stations
print(f"\n=== STEP 2: HUB CHECK FOR ORPHANED STATIONS ===")
s_stations = stations[stations['line_code'].astype(str).str.strip() == 'S'].copy()
for idx, row in s_stations.iterrows():
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    if sid not in ('S32', 'S33', 'S34'):
        continue
    ward = str(row.get('ward', '')).strip()
    pt = row.geometry
    
    nearby = []
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'S':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            nearby.append((other_lc, other['station_id'], other['name_en'], d))
    
    if nearby:
        print(f"  {sid} '{name}' ward={ward} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
        for lc, osid, oname, d in nearby:
            print(f"    {lc} {osid}: '{oname}' ({d:.0f}m)")
    else:
        print(f"  {sid} '{name}' ward={ward} ({row.geometry.y:.5f}, {row.geometry.x:.5f}) — NO HUB")

# Step 3: Check Zenrin's position
print(f"\n=== STEP 3: ZENRIN POSITION CHECK ===")
for idx, row in s_stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Zenrin':
        pos = get_position(row.geometry)
        print(f"  {row['station_id']} '{name}' seq={row['sequence']}")
        print(f"    Coords: ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
        print(f"    Position along line: {pos:.4f}")
        ward = str(row.get('ward', '')).strip()
        print(f"    Ward: {ward}")
        
        # Check what's around it
        all_s = s_stations.copy()
        all_s['pos'] = all_s.geometry.apply(get_position)
        all_s = all_s.sort_values('pos')
        for _, srow in all_s.iterrows():
            s_pos = srow['pos']
            if abs(s_pos - pos) < 0.05:
                print(f"    NEAR: {srow['station_id']} '{srow['name_en']}' pos={s_pos:.4f} ({srow.geometry.y:.5f}, {srow.geometry.x:.5f})")

# Step 4: Sort ALL S stations by position along line
print(f"\n=== STEP 4: REORDERING ALL S STATIONS ===")
positions = []
for idx, row in s_stations.iterrows():
    pos = get_position(row.geometry)
    positions.append((idx, row, pos))

positions.sort(key=lambda x: x[2])

for i, (idx, row, pos) in enumerate(positions, 1):
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    print(f"  {i:2d}.  {row['station_id']:6s}  {name:50s}  {ward:15s}  pos={pos:.4f}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Step 5: Rename S-New stations
print(f"\n=== STEP 5: RENAMING S-NEW STATIONS ===")
# Need proper names for the two "S-New" stations
# They're in Tatara/Kita area, between Kita-Tatara and Imaichi-Meimon
# Let me check what ward they're in and what's nearby
for idx, row, pos in positions:
    name = str(row.get('name_en', '')).strip()
    if name == 'S-New':
        ward = str(row.get('ward', '')).strip()
        print(f"  {row['station_id']} 'S-New' pos={pos:.4f} ward={ward} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
        # Check what stations are before and after
        i = positions.index((idx, row, pos))
        if i > 0:
            prev = positions[i-1]
            print(f"    Before: {prev[1]['station_id']} '{prev[1]['name_en']}' pos={prev[2]:.4f}")
        if i < len(positions)-1:
            nxt = positions[i+1]
            print(f"    After:  {nxt[1]['station_id']} '{nxt[1]['name_en']}' pos={nxt[2]:.4f}")

# Check spacing in the gap area
print(f"\n=== SPACING IN GAP AREA (S02 to S07 area) ===")
gap_indices = [(idx, row, pos) for idx, row, pos in positions if pos < 0.15]
for i in range(len(gap_indices)-1):
    idx1, row1, pos1 = gap_indices[i]
    idx2, row2, pos2 = gap_indices[i+1]
    dx = row2.geometry.x - row1.geometry.x
    dy = row2.geometry.y - row1.geometry.y
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {row1['station_id']} '{row1['name_en']}' -> {row2['station_id']} '{row2['name_en']}': {dist_m:.0f}m")

print(f"\n=== REPORT ===")
print(f"Total S stations: {len(positions)}")
print(f"Termini: {positions[0][1]['name_en']} (pos=0.0) -> {positions[-1][1]['name_en']} (pos=1.0)")
