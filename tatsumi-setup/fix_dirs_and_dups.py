import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Fix Yui-tani duplicate — the Tokuden Sakae Line s09 should be renamed
# The Sanshi Main Line s02 is the original Yui-tani (OR interchange)
# Tokuden Sakae Line s09 connects to Sakaemachi (M16) and Yui-tani (OR)
# Since it's a hub connecting to Sakaemachi, it should be Sakaemachi
print("=== FIXING YUI-TANI DUPLICATE ===\n")

for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    if name == 'Yui-tani' and 'Tokuden' in line:
        # This station connects to Sakaemachi (M16) — use that as the hub name
        metro_int = str(row.get('metro_interchange', '')).strip() if row.get('metro_interchange') else ''
        if 'Sakaemachi' in metro_int:
            stations.at[idx, 'name_en'] = 'Sakaemachi'
            # Find kanji from metro
            for _, mrow in gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg').iterrows():
                if str(mrow.get('name_en', '')).strip() == 'Sakaemachi':
                    stations.at[idx, 'name_jp'] = str(mrow.get('name_jp', '')).strip()
                    break
            print(f"  {line} s{seq:02d}  Yui-tani -> Sakaemachi (was duplicate, connects to M16 Sakaemachi)")
        else:
            # Rename to something else
            # Yui-tani is on the OR Okami Loop Line — this one is near it but not the same
            # Use Yui-tani-minami or similar
            pt = row.geometry
            # Find the original Yui-tani
            for _, row2 in stations.iterrows():
                if str(row2.get('name_en', '')).strip() == 'Yui-tani' and 'Sanshi' in str(row2.get('line_name', '')).strip():
                    base_pt = row2.geometry
                    dx = pt.x - base_pt.x
                    dy = pt.y - base_pt.y
                    if abs(dx) > abs(dy):
                        direction = 'Higashi' if dx > 0 else 'Nishi'
                    else:
                        direction = 'Minami' if dy > 0 else 'Kita'
                    new_name = f"Yui-tani-{direction}"
                    stations.at[idx, 'name_en'] = new_name
                    print(f"  {line} s{seq:02d}  Yui-tani -> {new_name} (directional fix)")
                    break

# Now check all directional suffixes for accuracy
print("\n=== CHECKING DIRECTIONAL SUFFIXES ===\n")

# Find all stations with directional suffixes
import re
directional_stations = []
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    match = re.match(r'^(.+)-(Kita|Minami|Higashi|Nishi)$', name)
    if match:
        base = match.group(1)
        direction = match.group(2)
        directional_stations.append((idx, name, base, direction, row.geometry))

# For each directional station, find the base station (or OR station with same name)
# and verify the direction is correct
issues = 0
for idx, name, base, direction, pt in directional_stations:
    # Find base station in OR or private stations
    base_pt = None
    
    # Check OR stations
    for _, orow in or_stations.iterrows():
        or_name = str(orow.get('name_en', '')).strip()
        or_mun = str(orow.get('municipality', '')).strip()
        if or_name == base or or_mun == base:
            base_pt = orow.geometry
            break
    
    # Check private stations
    if not base_pt:
        for _, prow in stations.iterrows():
            p_name = str(prow.get('name_en', '')).strip()
            if p_name == base and prow.geometry != pt:
                base_pt = prow.geometry
                break
    
    # If no base found, check if it's a municipality — find the OR station center for that municipality
    if not base_pt:
        # Find the centroid of all OR stations in that municipality
        mun_stations = [orow for _, orow in or_stations.iterrows() if str(orow.get('municipality', '')).strip() == base]
        if mun_stations:
            avg_x = sum(s.geometry.x for s in mun_stations) / len(mun_stations)
            avg_y = sum(s.geometry.y for s in mun_stations) / len(mun_stations)
            base_pt = type(mun_stations[0].geometry)(avg_x, avg_y)
    
    if base_pt:
        dx = pt.x - base_pt.x
        dy = pt.y - base_pt.y
        
        if abs(dx) > abs(dy):
            actual_dir = 'Higashi' if dx > 0 else 'Nishi'
        else:
            actual_dir = 'Minami' if dy > 0 else 'Kita'
        
        if actual_dir != direction:
            line = str(stations.at[idx, 'line_name']).strip()
            seq = int(stations.at[idx, 'sequence'])
            d = dist_km(pt, base_pt)
            correct_name = f"{base}-{actual_dir}"
            print(f"  WRONG: {line:40s} s{seq:02d}  {name} -> {correct_name}  (d={d:.1f}km)")
            stations.at[idx, 'name_en'] = correct_name
            issues += 1

print(f"\n  Fixed {issues} directional errors")

# Check for remaining duplicates
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
print(f"\n  Duplicates: {len(dups)}")
for n, c in dups.items():
    rows = stations[stations['name_en'] == n]
    pts = [(r, r.geometry) for _, r in rows.iterrows()]
    d = dist_km(pts[0][1], pts[1][1])
    print(f"    {n} ({c}x, {d:.2f}km apart)")

stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\n  Saved to {stations_path}")
