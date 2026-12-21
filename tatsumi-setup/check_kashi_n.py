import geopandas as gpd
import sys
from shapely.geometry import LineString, Point as P
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

# Find Kashi on other lines
print("=== KASHI STATIONS ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Kashi' or name == 'Kashi (S)':
        lc = str(row.get('line_code', '')).strip()
        ward = str(row.get('ward', '')).strip()
        print(f"  {row['station_id']} line={lc} seq={row['sequence']}: '{name}' ward={ward} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check N line geometry near Kashi
n_geom = lines[lines['letter code'].astype(str).str.strip() == 'N'].iloc[0].geometry

s_kashi = stations[(stations['name_en'].str.strip() == 'Kashi') | (stations['name_en'].str.strip() == 'Kashi (S)')]
if len(s_kashi) > 0:
    s_kashi = s_kashi.iloc[0]
    d_to_n = s_kashi.geometry.distance(n_geom) * 111000
    print(f"\n  Kashi (S line) distance to N line: {d_to_n:.0f}m")
    
    if d_to_n < 500:
        print(f"  Kashi is near the N line — can add as N line hub")
        
        # Find nearest point on N line
        p1, p2 = nearest_points(n_geom, s_kashi.geometry)
        print(f"  Nearest point on N line: ({p1.y:.5f}, {p1.x:.5f})")
        print(f"  Kashi (S) coords: ({s_kashi.geometry.y:.5f}, {s_kashi.geometry.x:.5f})")
        
        # Check what N line stations are nearby
        n_stations = stations[stations['line_code'].astype(str).str.strip() == 'N'].sort_values('sequence')
        print(f"\n  N line stations near Kashi:")
        for _, row in n_stations.iterrows():
            d = row.geometry.distance(s_kashi.geometry) * 111000
            if d < 3000:
                print(f"    {row['station_id']} seq{row['sequence']} '{row['name_en']}' ({row.geometry.y:.5f}, {row.geometry.x:.5f}) -> {d:.0f}m from Kashi")
        
        # Check where Kashi would fit on the N line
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
        
        kashi_pos = get_position(s_kashi.geometry)
        print(f"\n  Kashi position along N line: {kashi_pos:.4f}")
        
        # Show N line positions around Kashi
        print(f"\n  N line positions around Kashi:")
        for _, row in n_stations.iterrows():
            pos = get_position(row.geometry)
            if abs(pos - kashi_pos) < 0.05:
                d_to_kashi = row.geometry.distance(s_kashi.geometry) * 111000
                print(f"    {row['station_id']} seq{row['sequence']} '{row['name_en']}' pos={pos:.4f} -> {d_to_kashi:.0f}m from Kashi")
