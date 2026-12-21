import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Get all I line stations
i_stations = stations[stations['line_code'].astype(str).str.strip() == 'I'].sort_values('sequence')

print("=== I LINE HUB STATION CHECK ===\n")

# For each I line station, check if there are stations on other lines
# within 300m AND in the same ward — those are hub partners
for idx, row in i_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    pt = row.geometry
    
    # Find nearby stations on other lines
    nearby = []
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'I':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            nearby.append((other_lc, other['station_id'], other['name_en'], d, other_ward))
    
    if nearby:
        print(f"  {sid} seq{seq:2d}  {name}")
        print(f"    Ward: {ward}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
        
        # Check if names match
        all_match = True
        for lc, osid, oname, d, oward in nearby:
            match = "MATCH" if oname == name or name in oname or oname in name else "MISMATCH"
            if match == "MISMATCH":
                all_match = False
            print(f"    {lc} {osid}: '{oname}' ({d:.0f}m) [{match}]")
        
        if not all_match:
            # Rename the I station to NAME (I)
            new_name = f"{name} (I)"
            # But wait — Carl wants the I stations tagged, not the other way around
            # Actually re-reading: "check if all the I stations match the hub, then rename with NAME (I)"
            # So if the I station name doesn't match the hub name on the other line,
            # rename the I station to NAME (I) where NAME is... which name?
            # The hub name should be the one Carl manually set, which is likely the other line's name
            # Let me just report and let Carl decide
            print(f"    -> I station name '{name}' does NOT match all hub partners")
        
        # Check if any already have (I) tag
        has_tag = ' (I)' in name or '(I)' in name
        if has_tag:
            print(f"    -> Already has (I) tag")
        print()

# Now check: which I stations are hubs but DON'T have (I) tag and have mismatched names
print("\n=== I STATIONS NEEDING (I) TAG ===")
for idx, row in i_stations.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    pt = row.geometry
    
    if ' (I)' in name:
        continue  # already tagged
    
    nearby = []
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'I':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            nearby.append((other_lc, other['station_id'], other['name_en'], d))
    
    if nearby:
        mismatches = [n for _, _, n, _ in nearby if n != name]
        if mismatches:
            print(f"  {sid} '{name}' -> hub partners: {[(lc, n) for lc, _, n, _ in nearby]}")
