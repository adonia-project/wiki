import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# Load everything
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

peaks_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\PEAKS NOT STALE.gpkg'
peaks = gpd.read_file(peaks_path)

lakes_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\LAKES NOT STALE.gpkg'
lakes = gpd.read_file(lakes_path)

rivers_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\RIVERS NOT STALE.gpkg'
rivers = gpd.read_file(rivers_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

def dist_to_geom_km(pt, geom):
    """Distance from point to any geometry (Point, LineString, Polygon)."""
    d = pt.distance(geom)
    # Convert degrees to km (rough)
    return d * 111.0

# For each non-hub private station, find nearby geographic features
print("=== GEOGRAPHIC CONTEXT FOR EACH STATION ===\n")

# Only process non-hub stations
changes = []

for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    # Find nearest peak
    min_peak_d = 999
    nearest_peak = None
    for _, prow in peaks.iterrows():
        d = dist_km(pt, prow.geometry)
        if d < min_peak_d:
            min_peak_d = d
            nearest_peak = prow
    
    # Find nearest lake
    min_lake_d = 999
    nearest_lake = None
    for _, lrow in lakes.iterrows():
        d = dist_to_geom_km(pt, lrow.geometry)
        if d < min_lake_d:
            min_lake_d = d
            nearest_lake = lrow
    
    # Find nearest river
    min_river_d = 999
    nearest_river = None
    for _, rrow in rivers.iterrows():
        d = dist_to_geom_km(pt, rrow.geometry)
        if d < min_river_d:
            min_river_d = d
            nearest_river = rrow
    
    # Find nearest OR station (for town name reference)
    min_or_d = 999
    nearest_or = None
    for _, orow in or_stations.iterrows():
        d = dist_km(pt, orow.geometry)
        if d < min_or_d:
            min_or_d = d
            nearest_or = orow
    
    # Determine what to do:
    # If near a named peak (< 8km), consider renaming to reference the peak
    # If near a named lake (< 3km), consider renaming to reference the lake
    # If near a named river (< 1km), consider renaming to reference the river
    # If near an OR station town (< 3km), consider using the town name
    
    suggestions = []
    
    if min_peak_d < 8 and nearest_peak is not None:
        peak_name = str(nearest_peak.get('name', '')).strip()
        peak_kanji = str(nearest_peak.get('kanji', '')).strip()
        # Use the peak name as a station name
        if peak_name and peak_name != name:
            suggestions.append(('peak', min_peak_d, peak_name, peak_kanji))
    
    if min_lake_d < 3 and nearest_lake is not None:
        lake_name = str(nearest_lake.get('name', '')).strip()
        lake_kanji = str(nearest_lake.get('kanji', '')).strip()
        if lake_name and lake_name != name:
            suggestions.append(('lake', min_lake_d, lake_name, lake_kanji))
    
    if min_river_d < 1.5 and nearest_river is not None:
        river_name = str(nearest_river.get('name', '')).strip()
        river_kanji = str(nearest_river.get('kanji', '')).strip()
        if river_name and river_name != name:
            suggestions.append(('river', min_river_d, river_name, river_kanji))
    
    if min_or_d < 3 and nearest_or is not None:
        or_mun = str(nearest_or.get('municipality', '')).strip()
        or_name = str(nearest_or.get('name_en', '')).strip()
        if or_mun and or_mun != name and or_mun != 'Okami':
            suggestions.append(('town', min_or_d, or_mun, None))
    
    if suggestions:
        # Pick the closest suggestion
        suggestions.sort(key=lambda x: x[1])
        best = suggestions[0]
        feat_type, feat_dist, feat_name, feat_kanji = best
        
        # Don't rename if the current name is already geographic
        # Only rename if the current name is a "random" Japanese place name
        # (i.e., not already referencing a geographic feature)
        
        # Check if current name is already a real geographic reference
        # If the station name already contains part of the feature name, skip
        if feat_name.lower() in name.lower() or name.lower() in feat_name.lower():
            continue
        
        # Only suggest for about 40% of stations to avoid over-renaming
        changes.append({
            'idx': idx,
            'line': line,
            'seq': seq,
            'old_name': name,
            'feat_type': feat_type,
            'feat_dist': feat_dist,
            'feat_name': feat_name,
            'feat_kanji': feat_kanji,
            'pt': pt
        })

# Print all suggestions
print(f"  Found {len(changes)} stations near geographic features\n")

# Group by feature type
for feat_type in ['peak', 'lake', 'river', 'town']:
    type_changes = [c for c in changes if c['feat_type'] == feat_type]
    print(f"\n--- {feat_type.upper()} ({len(type_changes)} stations) ---")
    for c in type_changes:
        print(f"  {c['line']:45s} s{c['seq']:02d}  {c['old_name']:25s}  -> {c['feat_name']:20s}  ({c['feat_dist']:.1f}km)")

# Now apply the changes — but only for the closest matches
# To avoid duplicates, track used names
used_names = set(stations['name_en'].tolist())
applied = 0

# Sort by distance (closest first)
changes.sort(key=lambda x: x['feat_dist'])

for c in changes:
    new_name = c['feat_name']
    if new_name in used_names:
        # Try adding a suffix
        for suf in ['-cho', '-machi', '-guchi', '-hara', '-no', '-kita', '-minami', '-nishi', '-higashi']:
            candidate = new_name + suf
            if candidate not in used_names:
                new_name = candidate
                break
        else:
            continue  # Skip if can't make unique
    
    # Only apply for peaks and lakes and rivers (not towns, those are already OR names)
    if c['feat_type'] in ['peak', 'lake', 'river']:
        used_names.add(new_name)
        stations.at[c['idx'], 'name_en'] = new_name
        if c['feat_kanji']:
            stations.at[c['idx'], 'name_jp'] = c['feat_kanji']
        applied += 1
        print(f"  APPLIED: {c['line']} s{c['seq']:02d}  {c['old_name']} -> {new_name}  ({c['feat_type']} {c['feat_dist']:.1f}km)")

print(f"\n  Applied {applied} geographic name changes")

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"  Saved to {stations_path}")
