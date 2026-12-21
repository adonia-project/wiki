import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

i_geom = lines[lines['letter code'].astype(str).str.strip() == 'I'].iloc[0].geometry
coords = list(i_geom.coords)
total_length = i_geom.length

# Line geometry starts at Minami end, ends at Airport end
# Carl wants counting from Airport (Terminal 1) to the other terminus
# So we need to REVERSE the position — airport = seq 1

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
    return best_pos, min_dist

# Get all I line stations
i_stations = stations[stations['line_code'].astype(str).str.strip() == 'I'].copy()

print("=== CURRENT I LINE STATIONS ===")
for _, row in i_stations.iterrows():
    print(f"  {row['station_id']:6s} seq={row['sequence']}  {row['name_en']:50s}  ward={row.get('ward','?')}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Calculate positions
print("\n=== STATIONS BY POSITION (reversed: airport = 1) ===")
positions = []
for idx, row in i_stations.iterrows():
    pos, dist = get_position(row.geometry)
    # Reverse: 1.0 - pos so airport end (pos=1.0) becomes 0.0 (first)
    rev_pos = 1.0 - pos
    positions.append((idx, row, rev_pos, pos, dist))

positions.sort(key=lambda x: x[2])

for i, (idx, row, rev_pos, orig_pos, dist) in enumerate(positions, 1):
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    dist_m = dist * 111000
    print(f"  {i:2d}.  {row['station_id']:6s}  {name:50s}  ward={ward:15s}  rev_pos={rev_pos:.4f}  dist={dist_m:.0f}m  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Apply new numbering
print("\n=== APPLYING NEW NUMBERING ===")
for new_seq, (idx, row, rev_pos, orig_pos, dist) in enumerate(positions, 1):
    old_sid = str(row['station_id']).strip()
    old_seq = row['sequence']
    new_sid = f'I{new_seq:02d}'
    stations.at[idx, 'sequence'] = new_seq
    stations.at[idx, 'station_id'] = new_sid
    if old_sid != new_sid:
        print(f"  {old_sid} seq={old_seq} -> {new_sid} seq{new_seq}: {row.get('name_en','')}")

# Fix ward for stations with None ward
print("\n=== FIXING WARDS ===")
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

wards = gpd.read_file(wards_path)
muni = gpd.read_file(muni_gpkg)

for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'I':
        continue
    ward = str(row.get('ward', '')).strip()
    if ward == 'None' or ward == '' or ward == 'nan':
        pt = row.geometry
        found = False
        for _, wrow in wards.iterrows():
            if pt.within(wrow.geometry) or pt.touches(wrow.geometry):
                stations.at[idx, 'ward'] = wrow['ward']
                print(f"  {row['station_id']} '{row['name_en']}': ward -> {wrow['ward']}")
                found = True
                break
        if not found:
            for _, mrow in muni.iterrows():
                if pt.within(mrow.geometry) or pt.touches(mrow.geometry):
                    stations.at[idx, 'ward'] = mrow['Name']
                    print(f"  {row['station_id']} '{row['name_en']}': ward -> {mrow['Name']} (muni)")
                    break

# Print final I line
print("\n=== FINAL I LINE ===")
i_final = stations[stations['line_code'].astype(str).str.strip() == 'I'].sort_values('sequence')
for _, row in i_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    lat = row.geometry.y
    lon = row.geometry.x
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({lat:.5f}, {lon:.5f})")

# Check spacing
print("\n=== SPACING ===")
i_coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in i_final.iterrows()]
all_ok = True
for i in range(len(i_coords)-1):
    dx = i_coords[i+1][0] - i_coords[i][0]
    dy = i_coords[i+1][1] - i_coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 500:
        all_ok = False
        print(f"  TOO CLOSE: {i_coords[i][3]} {i_coords[i][2]} -> {i_coords[i+1][3]} {i_coords[i+1][2]} ({dist_m:.0f}m)")
    elif dist_m > 4000:
        all_ok = False
        print(f"  TOO FAR: {i_coords[i][3]} {i_coords[i][2]} -> {i_coords[i+1][3]} {i_coords[i+1][2]} ({dist_m:.0f}m)")
if all_ok:
    print("  All spacing OK (500m-4000m)")

# Duplicates
print("\n=== DUPLICATES ===")
dups = i_final[i_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

print(f"\nTotal I line: {len(i_final)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
