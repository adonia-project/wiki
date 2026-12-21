import geopandas as gpd
import pandas as pd
import sys
from shapely.geometry import Point
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

# Get the 13 metro line codes
metro_lines = sorted(lines['letter code'].astype(str).str.strip().unique())
print(f"Metro lines: {metro_lines}")

# Find all Z stations
z_stations = stations[stations['line_code'].astype(str).str.strip() == 'Z'].sort_values('sequence')
print(f"\nZ stations: {len(z_stations)}")

# For each Z station, find which metro line it's closest to (sitting on)
print("\n=== ASSIGNING Z STATIONS TO CORRECT LINES ===")

reassignments = []
for idx, row in z_stations.iterrows():
    pt = row.geometry
    best_line = None
    best_dist = 999
    
    for _, line_row in lines.iterrows():
        lc = str(line_row['letter code']).strip()
        dist = pt.distance(line_row.geometry)
        if dist < best_dist:
            best_dist = dist
            best_line = lc
    
    dist_m = best_dist * 111000
    name = str(row.get('name_en', '')).strip()
    sid = str(row.get('station_id', '')).strip()
    seq = row.get('sequence', 0)
    
    reassignments.append((idx, sid, name, best_line, dist_m, seq))
    print(f"  {sid} seq{seq}: {name} -> Line {best_line} ({dist_m:.0f}m from line)")

# Also check R station
r_stations = stations[stations['line_code'].astype(str).str.strip() == 'R']
for idx, row in r_stations.iterrows():
    pt = row.geometry
    best_line = None
    best_dist = 999
    for _, line_row in lines.iterrows():
        lc = str(line_row['letter code']).strip()
        dist = pt.distance(line_row.geometry)
        if dist < best_dist:
            best_dist = dist
            best_line = lc
    dist_m = best_dist * 111000
    name = str(row.get('name_en', '')).strip()
    sid = str(row.get('station_id', '')).strip()
    print(f"\n  {sid}: {name} -> Line {best_line} ({dist_m:.0f}m from line)")
    reassignments.append((idx, sid, name, best_line, dist_m, row.get('sequence', 0)))

# Apply reassignments
print("\n=== APPLYING REASSIGNMENTS ===")
for idx, sid, name, new_line, dist_m, old_seq in reassignments:
    old_line = str(stations.at[idx, 'line_code']).strip()
    stations.at[idx, 'line_code'] = new_line
    if old_line != new_line:
        print(f"  {sid}: {old_line} -> {new_line} ({name})")

# Now renumber ALL sequences on ALL lines
print("\n=== RENUMBERING ALL LINES ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    count = len(line_indices)
    
    # Need to sort by actual geographic order along the line, not just old sequence
    # Get the line geometry
    line_geom = lines[lines['letter code'].astype(str).str.strip() == lc]
    if len(line_geom) > 0:
        line_geom = line_geom.iloc[0].geometry
        # Sort stations by their position along the line (project onto line)
        def project_along(pt):
            return line_geom.project(pt)
        line_stations = stations[mask].copy()
        line_stations['dist_along'] = line_stations.geometry.apply(project_along)
        line_indices = line_stations.sort_values('dist_along').index
    else:
        line_indices = stations[mask].sort_values('sequence').index
    
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq
        # Also fix station_id to match line code
        new_id = f"{lc}{new_seq:02d}"
        old_id = str(stations.at[idx, 'station_id']).strip()
        stations.at[idx, 'station_id'] = new_id
    
    print(f"  {lc}: {count} stations, IDs {lc}01-{lc}{count:02d}")

# Verify
print("\n=== VERIFICATION ===")
station_lines = sorted(stations['line_code'].astype(str).str.strip().unique())
print(f"Station line codes: {station_lines}")
print(f"Metro line codes:   {metro_lines}")
print(f"In stations but not in lines: {set(station_lines) - set(metro_lines)}")

# Check for duplicate IDs
dups = stations[stations.duplicated(subset=['station_id'], keep=False)]
if len(dups) > 0:
    print(f"\nDUPLICATE IDs:")
    for _, row in dups.sort_values('station_id').iterrows():
        print(f"  {row['station_id']} ({row['line_code']}) {row['name_en']}")
else:
    print("No duplicate IDs!")

# Check for duplicate names on same line
print("\n=== DUPLICATES ON SAME LINE ===")
found = False
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        found = True
        for _, row in dups.sort_values('name_en').iterrows():
            print(f"  {lc}: {row['name_en']} ({row['station_id']})")
if not found:
    print("  None!")

print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
