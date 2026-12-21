import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

t_geom = lines[lines['letter code'].astype(str).str.strip() == 'T'].iloc[0].geometry
coords = list(t_geom.coords)
total_length = t_geom.length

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

t_stations = stations[stations['line_code'].astype(str).str.strip() == 'T'].sort_values('sequence')
print(f"=== T LINE — {len(t_stations)} stations ===")
for _, row in t_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    pos = get_position(row.geometry)
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  pos={pos:.4f}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check ordering
positions = []
for idx, row in t_stations.iterrows():
    pos = get_position(row.geometry)
    positions.append((idx, row, pos))

is_sorted = all(positions[i][2] <= positions[i+1][2] for i in range(len(positions)-1))
print(f"\n  In order: {is_sorted}")
if not is_sorted:
    print("  OUT OF ORDER:")
    for i in range(len(positions)-1):
        if positions[i][2] > positions[i+1][2]:
            print(f"    {positions[i][1]['station_id']} {positions[i][1]['name_en']} (pos={positions[i][2]:.4f})")
            print(f"      > {positions[i+1][1]['station_id']} {positions[i+1][1]['name_en']} (pos={positions[i+1][2]:.4f})")

# Full spacing
print(f"\n=== SPACING ===")
t_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in t_stations.iterrows()]
for i in range(len(t_list)-1):
    dx = t_list[i+1][0] - t_list[i][0]
    dy = t_list[i+1][1] - t_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    marker = ""
    if dist_m < 100:
        marker = " <-- DUPLICATE (same location)"
    elif dist_m < 300:
        marker = " <-- VERY TIGHT"
    elif dist_m < 500:
        marker = " <-- tight"
    print(f"  {t_list[i][3]} {t_list[i][2]} -> {t_list[i+1][3]} {t_list[i+1][2]}: {dist_m:.0f}m{marker}")

# Duplicates
print(f"\n=== DUPLICATES ===")
dups = t_stations[t_stations.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

# Hub check
print(f"\n=== HUB CHECK ===")
for idx, row in t_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    pt = row.geometry
    
    nearby = []
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'T':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            nearby.append((other_lc, other['station_id'], other['name_en'], d))
    
    if nearby:
        has_tag = ' (T)' in name
        print(f"  {sid} seq{int(row['sequence']):2d}  {name}")
        for lc, osid, oname, d in nearby:
            match = "MATCH" if oname == name or name in oname or oname in name else "MISMATCH"
            print(f"    {lc} {osid}: '{oname}' ({d:.0f}m) [{match}]")
        if has_tag:
            print(f"    -> Already has (T) tag")
        else:
            print(f"    -> NEEDS (T) TAG")
        print()

# Suspicious names
print(f"=== SUSPICIOUS NAMES ===")
for _, row in t_stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    if name in ('XX', 'None', '', 'nan') or len(name) < 2:
        print(f"  {row['station_id']}: '{name}' (ward={ward})")
    elif ward in ('None', '', 'nan'):
        print(f"  {row['station_id']}: '{name}' (NO WARD)")

print(f"\nTotal T line: {len(t_stations)} stations")
