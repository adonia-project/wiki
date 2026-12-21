import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro = gpd.read_file(path)

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Find Sakaemachi
for _, row in metro.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Sakaemachi' in name:
        pt = row.geometry
        ward = str(row.get('ward', '')).strip()
        sid = str(row.get('station_id', '')).strip()
        print(f"=== SAKAEMACHI ===")
        print(f"  Station ID: {sid}")
        print(f"  Ward: {ward}")
        print(f"  Position: ({pt.x:.4f}, {pt.y:.4f})")
        
        # Direction from Okami Chuo
        okami_chuo = None
        for _, r in metro.iterrows():
            if 'Okami Chuo' in str(r.get('name_en', '')).strip():
                okami_chuo = r.geometry
                break
        if okami_chuo:
            d = dist_km(pt, okami_chuo)
            dx = pt.x - okami_chuo.x
            dy = pt.y - okami_chuo.y
            if abs(dx) > abs(dy):
                direction = 'EAST' if dx > 0 else 'WEST'
            else:
                direction = 'NORTH' if dy > 0 else 'SOUTH'
            print(f"  Distance from Okami Chuo: {d:.1f}km {direction}")
            print(f"  dx={dx:+.4f} dy={dy:+.4f}")
        
        # Nearby metro stations (before and after on the line)
        line_code = str(row.get('line_code', '')).strip()
        seq = float(row.get('sequence', 0))
        print(f"\n  Line: {line_code}  sequence: {seq}")
        
        # Show neighbors on the same line
        neighbors = []
        for _, r in metro.iterrows():
            lc = str(r.get('line_code', '')).strip()
            s = float(r.get('sequence', 0))
            if lc == line_code and abs(s - seq) <= 2:
                n = str(r.get('name_en', '')).strip()
                w = str(r.get('ward', '')).strip()
                p = r.geometry
                neighbors.append((s, n, w, p))
        neighbors.sort()
        print(f"\n  Neighbors on {line_code} line:")
        for s, n, w, p in neighbors:
            d = dist_km(p, pt)
            marker = " <-- HERE" if abs(s - seq) < 0.1 else ""
            print(f"    M{s:02.0f}  {n:35s}  ward={w:15s}  {d:.1f}km{marker}")
        
        # Nearest OR stations
        print(f"\n  Nearest OR stations:")
        or_dists = []
        for _, r in or_stations.iterrows():
            n = str(r.get('name_en', '')).strip()
            l = str(r.get('line_name', '')).strip()
            d = dist_km(r.geometry, pt)
            or_dists.append((d, n, l))
        or_dists.sort()
        for d, n, l in or_dists[:5]:
            print(f"    {d:.1f}km  {n:25s}  ({l})")
        
        # What wards are nearby (within 2km)
        wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
        wards = gpd.read_file(wards_path)
        print(f"\n  Wards containing or near this point:")
        for _, wrow in wards.iterrows():
            ward_name = str(wrow.get('ward', '')).strip()
            if wrow.geometry.contains(pt):
                print(f"    INSIDE: {ward_name}")
            else:
                d = dist_km(wrow.geometry.centroid, pt)
                if d < 3:
                    print(f"    NEAR: {ward_name} ({d:.1f}km)")
