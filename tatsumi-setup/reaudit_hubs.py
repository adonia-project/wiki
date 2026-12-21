import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_stations = gpd.read_file(metro_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

# Re-audit all hubs with 500m threshold
print("=== HUB RE-AUDIT (after station moves) ===\n")

hub_count = 0
for idx, row in stations.iterrows():
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    name_en = str(row.get('name_en', '')).strip()
    
    # Find nearest OR station
    min_or_d = 999
    nearest_or = None
    for _, orow in or_stations.iterrows():
        d = dist_km(pt, orow.geometry)
        if d < min_or_d:
            min_or_d = d
            nearest_or = orow
    
    # Find nearest Metro station
    min_metro_d = 999
    nearest_metro = None
    for _, mrow in metro_stations.iterrows():
        d = dist_km(pt, mrow.geometry)
        if d < min_metro_d:
            min_metro_d = d
            nearest_metro = mrow
    
    is_hub = min_or_d < 0.5 or min_metro_d < 0.5
    
    # Update hub status
    stations.at[idx, 'is_hub'] = is_hub
    
    if is_hub:
        hub_count += 1
        hub_info = ''
        or_name = ''
        or_line = ''
        metro_name = ''
        metro_id = ''
        
        if min_or_d < 0.5:
            or_name = str(nearest_or.get('name_en', '')).strip()
            or_line = str(nearest_or.get('line_name', '')).strip()
            hub_info += f"OR: {or_name} ({or_line}) {min_or_d:.2f}km; "
            stations.at[idx, 'or_interchange'] = or_name
            stations.at[idx, 'or_line'] = or_line
        else:
            stations.at[idx, 'or_interchange'] = None
            stations.at[idx, 'or_line'] = None
        
        if min_metro_d < 0.5:
            metro_name = str(nearest_metro.get('name_en', '')).strip()
            metro_id = str(nearest_metro.get('station_id', '')).strip()
            hub_info += f"Metro: {metro_id} {metro_name} {min_metro_d:.2f}km"
            stations.at[idx, 'metro_interchange'] = metro_name
            stations.at[idx, 'metro_id'] = metro_id
        else:
            stations.at[idx, 'metro_interchange'] = None
            stations.at[idx, 'metro_id'] = None
        
        d_center = dist_km(pt, okami_chuo) if okami_chuo else 0
        
        # Check the current name — does it have a metro line tag like (M), (B), (A), etc.?
        has_tag = False
        tag = ''
        if '(' in name_en and ')' in name_en:
            tag_start = name_en.rfind('(')
            tag_end = name_en.rfind(')')
            if tag_end > tag_start:
                tag = name_en[tag_start+1:tag_end]
                if len(tag) <= 2:  # Line code like M, B, A, T, etc.
                    has_tag = True
        
        print(f"  {line:45s} s{seq:02d}  {name_en:30s}  d={d_center:.1f}km  {hub_info}")
        if has_tag:
            print(f"    *** HAS LINE TAG ({tag}) IN NAME ***")
    else:
        # Clear hub fields
        stations.at[idx, 'or_interchange'] = None
        stations.at[idx, 'or_line'] = None
        stations.at[idx, 'metro_interchange'] = None
        stations.at[idx, 'metro_id'] = None
        # Check if current name still has a line tag
        if '(' in name_en and ')' in name_en:
            tag_start = name_en.rfind('(')
            tag_end = name_en.rfind(')')
            if tag_end > tag_start:
                tag = name_en[tag_start+1:tag_end]
                if len(tag) <= 2:
                    print(f"  {line:45s} s{seq:02d}  {name_en:30s}  NOT HUB BUT HAS TAG ({tag})")

print(f"\n  Total hubs: {hub_count}")

# Now fix hub names — remove line tags and use clean station names
print("\n=== FIXING HUB NAMES ===\n")

for idx, row in stations.iterrows():
    if not row.get('is_hub'):
        continue
    
    name_en = str(row.get('name_en', '')).strip()
    or_name = str(row.get('or_interchange', '')).strip() if row.get('or_interchange') else ''
    metro_name = str(row.get('metro_interchange', '')).strip() if row.get('metro_interchange') else ''
    metro_id = str(row.get('metro_id', '')).strip() if row.get('metro_id') else ''
    
    # Determine the correct clean name
    # Priority: OR name (no tag), then Metro name (no tag)
    clean_name = None
    clean_kanji = None
    
    if or_name:
        # Get OR kanji
        for _, orow in or_stations.iterrows():
            if str(orow.get('name_en', '')).strip() == or_name:
                clean_name = or_name
                clean_kanji = str(orow.get('name_jp', '')).strip()
                break
    
    if not clean_name and metro_name:
        # Get Metro kanji — but strip the line tag from the name
        clean_name = metro_name
        for _, mrow in metro_stations.iterrows():
            if str(mrow.get('name_en', '')).strip() == metro_name:
                clean_kanji = str(mrow.get('name_jp', '')).strip()
                break
    
    if not clean_name:
        continue
    
    # Check if current name has a line tag that shouldn't be there
    if name_en != clean_name:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:45s} s{seq:02d}  {name_en} -> {clean_name}")
        stations.at[idx, 'name_en'] = clean_name
        if clean_kanji:
            stations.at[idx, 'name_jp'] = clean_kanji

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\nSaved to {stations_path}")

# Final hub summary
print("\n=== FINAL HUB LIST ===\n")
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        name = str(row.get('name_en', '')).strip()
        or_name = str(row.get('or_interchange', '')).strip() if row.get('or_interchange') else ''
        metro_name = str(row.get('metro_interchange', '')).strip() if row.get('metro_interchange') else ''
        metro_id = str(row.get('metro_id', '')).strip() if row.get('metro_id') else ''
        
        conn = ''
        if or_name:
            conn += f"OR={or_name} "
        if metro_name:
            conn += f"Metro={metro_id} {metro_name}"
        
        print(f"  {line:45s} s{seq:02d}  {name:30s}  {conn}")
