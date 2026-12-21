import geopandas as gpd
from shapely.geometry import Point
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Shinkansen
shinkansen_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Harujima Shinkansen Stations Snapped.gpkg'
shinkansen = gpd.read_file(shinkansen_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

# 1. AUDIT ALL REMAINING DIRECTIONALS
print("=== ALL REMAINING DIRECTIONAL STATIONS ===\n")

# Build name -> position lookup
name_to_pos = {}
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name:
        name_to_pos[name] = row.geometry

for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    is_hub = bool(row.get('is_hub', False))
    pt = row.geometry
    
    # Match Direction-BASE
    match1 = re.match(r'^(Higashi|Nishi|Minami|Kita)-(.+)', name)
    if match1:
        direction = match1.group(1)
        base = match1.group(2)
        
        # Find base station
        base_pt = name_to_pos.get(base)
        if base_pt:
            dlon = pt.x - base_pt.x
            dlat = pt.y - base_pt.y
            actual = 'East' if abs(dlon) > abs(dlat) and dlon > 0 else ('West' if abs(dlon) > abs(dlat) else ('North' if dlat > 0 else 'South'))
            dir_map = {'Higashi': 'East', 'Nishi': 'West', 'Minami': 'South', 'Kita': 'North'}
            claimed = dir_map[direction]
            wrong = (direction == 'Higashi' and dlon <= 0) or \
                    (direction == 'Nishi' and dlon >= 0) or \
                    (direction == 'Minami' and dlat >= 0) or \
                    (direction == 'Kita' and dlat <= 0)
            status = "*** WRONG ***" if wrong else "OK"
        else:
            dlon = dlat = 0
            actual = claimed = "?"
            status = "NO BASE"
        
        print(f"  {line:40s} s{seq:02d}  {name:28s}  hub={is_hub}  dlon={dlon:+.4f} dlat={dlat:+.4f}  actual={actual:>6s}  {status}")

# 2. TOKUYAMA vs SHINKANSEN
print("\n=== TOKUYAMA STATIONS ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'tokuyama' in name.lower() or 'Tokuyama' in name:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        is_hub = bool(row.get('is_hub', False))
        print(f"  {line:40s} s{seq:02d}  {name:28s}  hub={is_hub}  ({pt.x:.4f}, {pt.y:.4f})")

print("\n=== SHINKANSEN TOKUYAMA ===")
for _, row in shinkansen.iterrows():
    name = str(row.get('Name', '')).strip()
    if 'tokuyama' in name.lower() or 'Tokuyama' in name:
        pt = row.geometry
        print(f"  {name}  ({pt.x:.4f}, {pt.y:.4f})")
        
        # Find nearest OR station
        best_d = 999
        best_name = ""
        best_line = ""
        for _, srow in stations.iterrows():
            sname = str(srow.get('name_en', '')).strip()
            sline = str(srow.get('line_name', '')).strip()
            d = dist_km(pt, srow.geometry)
            if d < best_d:
                best_d = d
                best_name = sname
                best_line = sline
        print(f"  Nearest OR station: {best_name} ({best_line}) at {best_d:.1f}km")

# 3. YAMAGATA STATIONS
print("\n=== ALL YAMAGATA STATIONS ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'yamagata' in name.lower() or 'Yamagata' in name:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        is_hub = bool(row.get('is_hub', False))
        or_ic = str(row.get('or_interchange', '')).strip()
        kanji = str(row.get('name_jp', '')).strip()
        print(f"  {line:40s} s{seq:02d}  {name:28s}  {kanji:16s}  hub={is_hub}  ({pt.x:.4f}, {pt.y:.4f})  or_ic={or_ic}")

# 4. HAZU AND SHITARA STATIONS
print("\n=== HAZU STATIONS ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'hazu' in name.lower() or 'Hazu' in name:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        is_hub = bool(row.get('is_hub', False))
        print(f"  {line:40s} s{seq:02d}  {name:28s}  hub={is_hub}  ({pt.x:.4f}, {pt.y:.4f})")

print("\n=== SHITARA STATIONS ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'shitara' in name.lower() or 'Shitara' in name:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        is_hub = bool(row.get('is_hub', False))
        print(f"  {line:40s} s{seq:02d}  {name:28s}  hub={is_hub}  ({pt.x:.4f}, {pt.y:.4f})")
