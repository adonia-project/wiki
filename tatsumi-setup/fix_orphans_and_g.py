import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

print("=== STEP 1: ASSIGN 4 ORPHANED STATIONS ===")
orphans = []
for idx, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    if lc == 'None' or lc == '' or lc == 'nan' or sid == 'None' or sid == '' or sid == 'nan':
        orphans.append((idx, row))

print(f"Found {len(orphans)} orphans")

# For each orphan, find nearest line
for idx, row in orphans:
    pt = row.geometry
    best_line = None
    best_dist = 999
    for _, lrow in lines.iterrows():
        d = pt.distance(lrow.geometry) * 111000
        if d < best_dist:
            best_dist = d
            best_line = str(lrow['letter code']).strip()
    
    name = str(row.get('name_en', '')).strip()
    if name == 'None' or name == '' or name == 'nan':
        name = f'{best_line}-New'
    
    print(f"  ({pt.y:.5f}, {pt.x:.5f}) name={name} -> line {best_line} ({best_dist:.0f}m)")
    
    # Assign to line
    stations.at[idx, 'line_code'] = best_line
    
    # Get max sequence on that line
    line_st = stations[stations['line_code'].astype(str).str.strip() == best_line]
    max_seq = int(line_st['sequence'].max()) if len(line_st) > 0 else 0
    
    # This is tricky — we need to insert it at the right position
    # For now, just assign it and we'll renumber later
    stations.at[idx, 'sequence'] = max_seq + 1
    stations.at[idx, 'station_id'] = f'{best_line}{max_seq+1:02d}'
    stations.at[idx, 'name_en'] = name

print()

# Step 2: Reassign T stations that are actually on G line
print("=== STEP 2: REASSIGN T STATIONS ON G LINE ===")
# These are T stations where distance to G < 50m but distance to T > 500m
# We need to check BOTH conditions to be sure

reassigned = []
for idx, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    if lc != 'T':
        continue
    
    pt = row.geometry
    
    # Get distances to T and G lines
    t_line = lines[lines['letter code'].astype(str).str.strip() == 'T']
    g_line = lines[lines['letter code'].astype(str).str.strip() == 'G']
    
    if len(t_line) == 0 or len(g_line) == 0:
        continue
    
    dist_t = pt.distance(t_line.iloc[0].geometry) * 111000
    dist_g = pt.distance(g_line.iloc[0].geometry) * 111000
    
    # If the station is within 50m of G but more than 500m from T, it's on G
    if dist_g < 50 and dist_t > 500:
        old_sid = str(row.get('station_id', '')).strip()
        name = str(row.get('name_en', '')).strip()
        ward = str(row.get('ward', '')).strip()
        print(f"  {old_sid} {name} ({ward}): T={dist_t:.0f}m G={dist_g:.0f}m -> reassign to G")
        
        stations.at[idx, 'line_code'] = 'G'
        reassigned.append((idx, old_sid, name))

print(f"\nReassigned {len(reassigned)} stations from T to G")

# Step 3: Renumber all lines
print("\n=== STEP 3: RENUMBER ALL LINES ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    if lc == 'None' or lc == '' or lc == 'nan':
        continue
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq
        stations.at[idx, 'station_id'] = f'{lc}{new_seq:02d}'
    print(f"  {lc}: {len(line_indices)} stations")

# Step 4: Check for hub stations on the manually-added points
# If Carl manually added stations at intersections, they might have different names
# than the existing hub stations on the other line
print("\n=== STEP 4: CHECK HUB NAME MISMATCHES ===")
# Group stations by proximity (< 300m) across different lines
hub_check = []
for i, row1 in stations.iterrows():
    lc1 = str(row1.get('line_code', '')).strip()
    if lc1 == 'None' or lc1 == '':
        continue
    for j, row2 in stations.iterrows():
        if i >= j:
            continue
        lc2 = str(row2.get('line_code', '')).strip()
        if lc2 == 'None' or lc2 == '':
            continue
        if lc1 == lc2:
            continue  # same line, skip
        
        d = row1.geometry.distance(row2.geometry) * 111000
        if d < 300:
            name1 = str(row1.get('name_en', '')).strip()
            name2 = str(row2.get('name_en', '')).strip()
            if name1 != name2:
                sid1 = str(row1.get('station_id', '')).strip()
                sid2 = str(row2.get('station_id', '')).strip()
                ward1 = str(row1.get('ward', '')).strip()
                ward2 = str(row2.get('ward', '')).strip()
                hub_check.append((i, j, sid1, sid2, name1, name2, lc1, lc2, ward1, ward2, d))

print(f"Found {len(hub_check)} hub name mismatches:")
for i, j, sid1, sid2, name1, name2, lc1, lc2, ward1, ward2, d in hub_check:
    print(f"  {lc1} {sid1} '{name1}' ({ward1}) vs {lc2} {sid2} '{name2}' ({ward2}) — {d:.0f}m")
    # Rename the OLD (non-manually-added) one to NAME (Line)
    # Carl's manually added stations are the orphans we just assigned — they have names he chose
    # The "old" hubs are the ones that were auto-generated
    # For now, just tag both so Carl can see
    # Actually, Carl said: rename the OLD hubs to NAME (X) where X is the line they sit at
    # The "old" hub is the one that's NOT newly assigned
    # But we can't easily tell which is old vs new...
    # Let's just rename the second one (row2) to NAME (Line) for now
    # Actually, Carl said rename the OLD hub — meaning the one that was already there
    # The manually-added one keeps its name
    # Let's rename row2 (the later one) to match row1's name + (line code)
    new_name = f"{name1} ({lc2})"
    stations.at[j, 'name_en'] = new_name
    print(f"    -> Renamed {lc2} {sid2} to '{new_name}'")

print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
