import geopandas as gpd
import pandas as pd
import sys
from shapely.geometry import Point
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path)
muni = gpd.read_file(muni_gpkg)

print(f"Loaded {len(stations)} stations, {len(lines)} lines")

# Original station IDs (Carl'snamed)
original_ids = set()
for sid in stations['station_id'].astype(str):
    s = sid.strip()
    if s.startswith(('M', 'Z', 'T', 'A', 'B', 'K')) and s[1:3].isdigit():
        original_ids.add(s)
    elif s in ('C01', 'S01', 'S02', 'S03', 'S04', 'I01', 'I02', 'I03', 'I04'):
        original_ids.add(s)
    elif s == 'R01':
        original_ids.add(s)

# Step 1: Find ALL line intersections
print("\n=== FINDING LINE INTERSECTIONS ===")
intersections = []
for i, l1 in lines.iterrows():
    for j, l2 in lines.iterrows():
        if i >= j:
            continue
        lc1 = str(l1['letter code']).strip()
        lc2 = str(l2['letter code']).strip()
        
        crossing = l1.geometry.intersection(l2.geometry)
        if crossing.is_empty:
            # Check if lines come within 300m
            dist = l1.geometry.distance(l2.geometry)
            if dist < 0.003 and dist > 0:
                p1, p2 = nearest_points(l1.geometry, l2.geometry)
                mid = Point((p1.x + p2.x)/2, (p1.y + p2.y)/2)
                intersections.append((lc1, lc2, mid))
            continue
        
        if crossing.geom_type == 'Point':
            intersections.append((lc1, lc2, crossing))
        elif crossing.geom_type == 'MultiPoint':
            for pt in crossing.geoms:
                intersections.append((lc1, lc2, pt))
        elif crossing.geom_type == 'GeometryCollection':
            for geom in crossing.geoms:
                if geom.geom_type == 'Point':
                    intersections.append((lc1, lc2, geom))

print(f"Found {len(intersections)} intersection points")

# Step 2: For each intersection, check what stations exist nearby
print("\n=== AUDITING INTERSECTIONS ===")

hub_threshold = 0.002  # 200m — stations within this are "at" the intersection

hub_report = []
new_hub_stations = []
stations_to_remove = []

for lc1, lc2, pt in intersections:
    # Find all stations near this point on both lines
    nearby = []
    for idx, row in stations.iterrows():
        lc = str(row.get('line_code', '')).strip()
        if lc not in (lc1, lc2):
            continue
        d = row.geometry.distance(pt)
        if d < hub_threshold:
            nearby.append((idx, row, d))
    
    # Separate by line
    st_line1 = [(idx, row, d) for idx, row, d in nearby if str(row.get('line_code', '')).strip() == lc1]
    st_line2 = [(idx, row, d) for idx, row, d in nearby if str(row.get('line_code', '')).strip() == lc2]
    
    # Sort by distance
    st_line1.sort(key=lambda x: x[2])
    st_line2.sort(key=lambda x: x[2])
    
    # Determine the hub name
    # Priority: original station > generated station
    # If both exist, use the original's name
    hub_name_en = None
    hub_name_jp = None
    
    # Check for original stations
    for idx, row, d in st_line1 + st_line2:
        sid = str(row.get('station_id', '')).strip()
        if sid in original_ids:
            hub_name_en = str(row.get('name_en', ''))
            hub_name_jp = str(row.get('name_jp', ''))
            break
    
    # If no original, check for generated stations with proper names (not single-word replacements)
    if not hub_name_en:
        for idx, row, d in st_line1 + st_line2:
            name = str(row.get('name_en', ''))
            # Skip generic hub names and single-word replacements
            if 'Intersection' not in name and '-' in name:
                hub_name_en = name
                hub_name_jp = str(row.get('name_jp', ''))
                break
    
    # If still no name, generate one from the ward + geography
    if not hub_name_en:
        ward = 'Unknown'
        for _, mrow in muni.iterrows():
            if pt.within(mrow.geometry) or pt.touches(mrow.geometry):
                ward = mrow['Name']
                break
        
        if ward != 'Unknown' and ward != 'Okami':
            # Suburban — use municipality name
            hub_name_en = ward
            hub_name_jp = ward
        else:
            # Urban — use a compound name from nearby station context
            # Find nearest original station on either line
            nearest_orig = None
            nearest_dist = 999
            for _, row in stations.iterrows():
                sid = str(row.get('station_id', '')).strip()
                if sid not in original_ids:
                    continue
                lc = str(row.get('line_code', '')).strip()
                if lc not in (lc1, lc2):
                    continue
                d = row.geometry.distance(pt)
                if d < nearest_dist:
                    nearest_dist = d
                    nearest_orig = row
            
            if nearest_orig is not None and nearest_dist < 0.01:
                # Direction from nearest original to intersection
                orig_pt = nearest_orig.geometry
                dlat = pt.y - orig_pt.y
                dlon = pt.x - orig_pt.x
                
                if abs(dlat) > abs(dlon):
                    if dlat < 0:  # south (more negative in SH)
                        prefix = 'Minami'
                    else:
                        prefix = 'Kita'
                else:
                    if dlon < 0:
                        prefix = 'Nishi'
                    else:
                        prefix = 'Higashi'
                
                orig_name = str(nearest_orig.get('name_en', ''))
                # If original name is compound, use the base part
                if '-' in orig_name:
                    base = orig_name.split('-')[-1]  # last part
                else:
                    base = orig_name
                hub_name_en = f'{prefix}-{base}'
                hub_name_jp = str(nearest_orig.get('name_jp', ''))
            else:
                # Use ward name
                hub_name_en = ward if ward != 'Unknown' else f'{lc1}-{lc2} Junction'
                hub_name_jp = hub_name_en
    
    # Now ensure both lines have a station at this point with the hub name
    # For each line, find the closest station and rename it, or add a new one
    
    for line_stations, lc in [(st_line1, lc1), (st_line2, lc2)]:
        if len(line_stations) == 0:
            # No station nearby — add one
            line_geom = lines[lines['letter code'].astype(str).str.strip() == lc].iloc[0].geometry
            snapped = nearest_points(line_geom, pt)[0]
            
            ward = 'Unknown'
            for _, mrow in muni.iterrows():
                if snapped.within(mrow.geometry) or snapped.touches(mrow.geometry):
                    ward = mrow['Name']
                    break
            
            line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
            max_seq = int(line_st['sequence'].max()) if len(line_st) > 0 else 0
            
            new_hub_stations.append({
                'station_id': f'{lc}H{max_seq+1:02d}',
                'name_en': hub_name_en,
                'name_jp': hub_name_jp,
                'line_code': lc,
                'sequence': max_seq + 1,
                'ward': ward,
                'geometry': snapped
            })
            hub_report.append(f'  ADD {lc} at {lc1}x{lc2}: {hub_name_en}')
        else:
            # Station exists — rename it to the hub name
            idx, row, d = line_stations[0]  # closest one
            current_name = str(row.get('name_en', ''))
            sid = str(row.get('station_id', '')).strip()
            
            if sid in original_ids:
                # This is an original — use ITS name as the hub name instead
                hub_name_en = current_name
                hub_name_jp = str(row.get('name_jp', ''))
                hub_report.append(f'  ORIG {lc} at {lc1}x{lc2}: {current_name} (original, keeps name)')
            elif current_name != hub_name_en:
                # Rename generated station to match hub
                stations.at[idx, 'name_en'] = hub_name_en
                stations.at[idx, 'name_jp'] = hub_name_jp
                hub_report.append(f'  RENAME {lc} at {lc1}x{lc2}: {current_name} -> {hub_name_en}')
            else:
                hub_report.append(f'  OK {lc} at {lc1}x{lc2}: {current_name}')
    
    # Also update the other line's station to match
    # (the hub name might have changed if we found an original)
    for line_stations, lc in [(st_line1, lc1), (st_line2, lc2)]:
        if len(line_stations) > 0:
            idx, row, d = line_stations[0]
            sid = str(row.get('station_id', '')).strip()
            if sid not in original_ids:
                stations.at[idx, 'name_en'] = hub_name_en
                stations.at[idx, 'name_jp'] = hub_name_jp

# Print report
print("\n=== HUB AUDIT REPORT ===")
for line in hub_report:
    print(line)

# Add new hub stations
if new_hub_stations:
    new_gdf = gpd.GeoDataFrame(new_hub_stations, crs='EPSG:4326')
    stations = pd.concat([stations, new_gdf], ignore_index=True)
    stations = gpd.GeoDataFrame(stations, crs='EPSG:4326')

# Fix sequences
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

print(f"\n=== SUMMARY ===")
print(f"Total stations: {len(stations)}")
print(f"New hub stations added: {len(new_hub_stations)}")

# Print all hubs
print("\n=== ALL HUB STATIONS ===")
# Find stations that appear on multiple lines with the same name
name_lines = {}
for _, row in stations.iterrows():
    name = str(row.get('name_en', ''))
    lc = str(row.get('line_code', '')).strip()
    if name not in name_lines:
        name_lines[name] = set()
    name_lines[name].add(lc)

for name, lcs in sorted(name_lines.items()):
    if len(lcs) >= 2:
        print(f"  {name}: lines {', '.join(sorted(lcs))}")

stations.to_file(stations_path, driver='GPKG')
print(f"\nSaved")
