import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

g_stations = stations[stations['line_code'].astype(str).str.strip() == 'G'].sort_values('sequence')

# For each pair of too-close stations, report the full context
pairs = [
    (16, 17, "Dori-machi", "Higashi Sanno", 44),
    (22, 23, "Aoyama", "Aoyama", 10),
    (24, 25, "Rakuan-cho", "City Hall", 13),
    (27, 28, "Shiba Park", "Akatsuki-cho", 13),
    (32, 33, "Takagawa", "Takagawa (G)", 0),
    (33, 34, "Takagawa (G)", "Takagawa (G)", 112),
    (39, 40, "Tobe Museum", "Tobe", 0),
]

print("=== G LINE MERGE ANALYSIS ===\n")

for seq1, seq2, name1, name2, dist in pairs:
    s1 = g_stations[g_stations['sequence'] == seq1].iloc[0]
    s2 = g_stations[g_stations['sequence'] == seq2].iloc[0]
    
    print(f"--- PAIR: seq{seq1} & seq{seq2} ({dist}m apart) ---")
    print(f"  Station A: {s1['station_id']} '{s1['name_en']}'")
    print(f"    Ward: {s1.get('ward','?')}")
    print(f"    Coords: ({s1.geometry.y:.5f}, {s1.geometry.x:.5f})")
    
    print(f"  Station B: {s2['station_id']} '{s2['name_en']}'")
    print(f"    Ward: {s2.get('ward','?')}")
    print(f"    Coords: ({s2.geometry.y:.5f}, {s2.geometry.x:.5f})")
    
    # Check what other lines have stations near this point (within 300m)
    nearby = []
    for _, row in stations.iterrows():
        lc = str(row.get('line_code', '')).strip()
        if lc == 'G':
            continue
        d = row.geometry.distance(s1.geometry) * 111000
        if d < 300:
            nearby.append((lc, row['station_id'], row['name_en'], d))
    
    if nearby:
        print(f"  Nearby stations on OTHER lines (within 300m of Station A):")
        for lc, sid, name, d in sorted(nearby):
            print(f"    {lc} {sid}: {name} ({d:.0f}m)")
    else:
        print(f"  No nearby stations on other lines")
    
    # Check context: what stations are before and after on the G line
    if seq1 > 1:
        prev = g_stations[g_stations['sequence'] == seq1 - 1]
        if len(prev) > 0:
            prev = prev.iloc[0]
            d_prev = prev.geometry.distance(s1.geometry) * 111000
            print(f"  Before: {prev['station_id']} '{prev['name_en']}' ({d_prev:.0f}m before A)")
    
    if seq2 < 40:
        nxt = g_stations[g_stations['sequence'] == seq2 + 1]
        if len(nxt) > 0:
            nxt = nxt.iloc[0]
            d_next = s2.geometry.distance(nxt.geometry) * 111000
            print(f"  After: {nxt['station_id']} '{nxt['name_en']}' ({d_next:.0f}m after B)")
    
    print()

# Also check the 4.2km gap
print("--- GAP: seq35 & seq36 (4162m) ---")
s35 = g_stations[g_stations['sequence'] == 35].iloc[0]
s36 = g_stations[g_stations['sequence'] == 36].iloc[0]
print(f"  Before: {s35['station_id']} '{s35['name_en']}' ({s35.geometry.y:.5f}, {s35.geometry.x:.5f}) ward={s35.get('ward','?')}")
print(f"  After:  {s36['station_id']} '{s36['name_en']}' ({s36.geometry.y:.5f}, {s36.geometry.x:.5f}) ward={s36.get('ward','?')}")
# Check if any other line has stations in this gap
mid_x = (s35.geometry.x + s36.geometry.x) / 2
mid_y = (s35.geometry.y + s36.geometry.y) / 2
from shapely.geometry import Point
midpt = Point(mid_x, mid_y)
nearby_gap = []
for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    if lc == 'G':
        continue
    d = row.geometry.distance(midpt) * 111000
    if d < 3000:
        nearby_gap.append((lc, row['station_id'], row['name_en'], d))
if nearby_gap:
    print(f"  Other line stations near midpoint of gap:")
    for lc, sid, name, d in sorted(nearby_gap):
        print(f"    {lc} {sid}: {name} ({d:.0f}m from midpoint)")
else:
    print(f"  No other line stations near midpoint")
