import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

lakes_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\LAKES NOT STALE.gpkg'
lakes = gpd.read_file(lakes_path)

rivers_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\RIVERS NOT STALE.gpkg'
rivers = gpd.read_file(rivers_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

def dist_to_geom_km(pt, geom):
    return pt.distance(geom) * 111.0

# 1. Fix Minami-Akita duplicate
print("=== FIXING MINAMI-AKITA DUPLICATE ===\n")
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Minami-Akita':
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        print(f"  {line:45s} s{seq:02d}  {name}  ({pt.x:.4f}, {pt.y:.4f})")

# Find the two Minami-Akita stations
minami_akita_indices = []
for idx, row in stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Minami-Akita':
        minami_akita_indices.append((idx, row))

# The one on Akitetsu Yunohara Line s03 should be renamed — it was Carl's specific change "Takasugi" that got overwritten
# Check which one is on which line
for idx, row in minami_akita_indices:
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if 'Yunohara' in line:
        # This was supposed to be Takasugi (Carl's specific change)
        # But it got overwritten to Akita-cho then to Minami-Akita
        # Wait no — Akita-kita was supposed to be Takasugi
        # Let me check...
        # Carl's changes: Akita-kita -> Takasugi, Akita-cho -> Minami-Akita
        # So the Akita Line s38 = Minami-Akita (correct, from Akita-cho)
        # The Yunohara Line s03 = Minami-Akita (was Akita-cho, from Akita-kita -> Takasugi... no)
        # Actually: Yunohara s03 was Akita-kita -> Takasugi (Carl's change)
        # But then rename_priority changed it to Akita-cho
        # Then final_simplify changed Akita-cho to Minami-Akita
        # So this should be Takasugi
        print(f"  FIXING: {line} s{seq:02d}  Minami-Akita -> Takasugi (Carl's original change)")
        stations.at[idx, 'name_en'] = 'Takasugi'

# 2. Check lakes and rivers near Fukushima line stations
print("\n=== CHECKING LAKES/RIVERS NEAR FUKUSHIMA LINE ===\n")

for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    if 'Fukushima' not in line:
        continue
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    seq = int(row.get('sequence', 0))
    
    # Check nearest lake
    min_lake_d = 999
    nearest_lake = None
    for _, lrow in lakes.iterrows():
        d = dist_to_geom_km(pt, lrow.geometry)
        if d < min_lake_d:
            min_lake_d = d
            nearest_lake = lrow
    
    # Check nearest river
    min_river_d = 999
    nearest_river = None
    for _, rrow in rivers.iterrows():
        d = dist_to_geom_km(pt, rrow.geometry)
        if d < min_river_d:
            min_river_d = d
            nearest_river = rrow
    
    lake_name = str(nearest_lake.get('name', '')).strip() if nearest_lake is not None else ''
    river_name = str(nearest_river.get('name', '')).strip() if nearest_river is not None else ''
    
    print(f"  s{seq:02d}  {name:25s}  lake={lake_name}({min_lake_d:.1f}km)  river={river_name}({min_river_d:.1f}km)")

# 3. Also check ALL lines for any stations near lakes (< 10km) or rivers (< 2km)
print("\n=== ALL STATIONS NEAR LAKES (< 10km) ===\n")
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    min_lake_d = 999
    nearest_lake = None
    for _, lrow in lakes.iterrows():
        d = dist_to_geom_km(pt, lrow.geometry)
        if d < min_lake_d:
            min_lake_d = d
            nearest_lake = lrow
    
    if min_lake_d < 10:
        lake_name = str(nearest_lake.get('name', '')).strip()
        lake_kanji = str(nearest_lake.get('kanji', '')).strip()
        print(f"  {line:45s} s{seq:02d}  {name:25s}  lake={lake_name}({min_lake_d:.1f}km)")

print("\n=== ALL STATIONS NEAR RIVERS (< 2km) ===\n")
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    min_river_d = 999
    nearest_river = None
    for _, rrow in rivers.iterrows():
        d = dist_to_geom_km(pt, rrow.geometry)
        if d < min_river_d:
            min_river_d = d
            nearest_river = rrow
    
    if min_river_d < 2:
        river_name = str(nearest_river.get('name', '')).strip()
        river_kanji = str(nearest_river.get('kanji', '')).strip()
        print(f"  {line:45s} s{seq:02d}  {name:25s}  river={river_name}({min_river_d:.1f}km)")

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\nSaved to {stations_path}")
