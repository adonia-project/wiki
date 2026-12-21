import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

n_geom = lines[lines['letter code'].astype(str).str.strip() == 'N'].iloc[0].geometry
coords = list(n_geom.coords)
total_length = n_geom.length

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

n_stations = stations[stations['line_code'].astype(str).str.strip() == 'N'].sort_values('sequence')
print(f"=== CURRENT N LINE — {len(n_stations)} stations ===")
for _, row in n_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    pos = get_position(row.geometry)
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  pos={pos:.4f}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check ordering
positions = []
for idx, row in n_stations.iterrows():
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
n_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in n_stations.iterrows()]
for i in range(len(n_list)-1):
    dx = n_list[i+1][0] - n_list[i][0]
    dy = n_list[i+1][1] - n_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    marker = ""
    if dist_m < 500:
        marker = " <-- TOO CLOSE"
    elif dist_m > 4000:
        marker = " <-- TOO FAR"
    print(f"  {n_list[i][3]} {n_list[i][2]} -> {n_list[i+1][3]} {n_list[i+1][2]}: {dist_m:.0f}m{marker}")

# Focus on the gap between Kuninushi and Aigawa
print(f"\n=== KUNINUSHI TO AIGAWA DETAIL ===")
kuninushi = n_stations[n_stations['name_en'].str.strip().str.contains('Kuninushi')]
aigawa = n_stations[n_stations['name_en'].str.strip() == 'Aigawa']
if len(kuninushi) > 0 and len(aigawa) > 0:
    kun = kuninushi.iloc[0]
    aig = aigawa.iloc[0]
    dx = aig.geometry.x - kun.geometry.x
    dy = aig.geometry.y - kun.geometry.y
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"  {kun['station_id']} {kun['name_en']} ({kun.geometry.y:.5f}, {kun.geometry.x:.5f})")
    print(f"  {aig['station_id']} {aig['name_en']} ({aig.geometry.y:.5f}, {aig.geometry.x:.5f})")
    print(f"  Distance: {dist_m:.0f}m")
    
    # Check what's on the N line geometry between these two
    kun_pos = get_position(kun.geometry)
    aig_pos = get_position(aig.geometry)
    print(f"  Positions: Kuninushi={kun_pos:.4f}, Aigawa={aig_pos:.4f}")
    
    # Find midpoint along the line
    mid_pos = (kun_pos + aig_pos) / 2
    target_length = mid_pos * total_length
    cumulative = 0.0
    for i in range(len(coords) - 1):
        seg = LineString([coords[i], coords[i+1]])
        seg_len = seg.length
        if cumulative + seg_len >= target_length:
            frac = (target_length - cumulative) / seg_len
            mid_x = coords[i][0] + frac * (coords[i+1][0] - coords[i][0])
            mid_y = coords[i][1] + frac * (coords[i+1][1] - coords[i][1])
            print(f"  Midpoint along line: ({mid_y:.5f}, {mid_x:.5f})")
            
            # Check ward
            wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
            wards = gpd.read_file(wards_path)
            mid_pt = P(mid_x, mid_y)
            for _, wrow in wards.iterrows():
                if mid_pt.within(wrow.geometry) or mid_pt.touches(wrow.geometry):
                    print(f"  Midpoint ward: {wrow['ward']}")
                    break
            break
        cumulative += seg_len
    
    # Check if any other line stations are near the midpoint (potential hub)
    print(f"\n  Nearby stations on other lines:")
    for _, row in stations.iterrows():
        lc = str(row.get('line_code', '')).strip()
        if lc == 'N':
            continue
        d = row.geometry.distance(P(mid_x, mid_y)) * 111000
        if d <= 500:
            print(f"    {lc} {row['station_id']}: '{row['name_en']}' ({d:.0f}m)")
