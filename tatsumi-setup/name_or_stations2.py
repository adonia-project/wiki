import geopandas as gpd
import sys, os, re
from shapely.geometry import Point
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# LOAD ALL DATA
# ============================================================

# OR stations v5 (already has some names from first pass)
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5.gpkg'
stations = gpd.read_file(stations_path, layer='OR Stations')

# Prefecture boundaries — need to reproject to EPSG:4326
pref_dir = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\OKAIKEN PREFECTURES'
pref_files = sorted([f for f in os.listdir(pref_dir) if f.endswith('.gpkg')])
pref_gdfs = []
for f in pref_files:
    path = os.path.join(pref_dir, f)
    gdf = gpd.read_file(path)
    if gdf.crs and gdf.crs != 'EPSG:4326':
        gdf = gdf.to_crs('EPSG:4326')
    pref_gdfs.append(gdf)
prefecture = gpd.GeoDataFrame(gpd.pd.concat(pref_gdfs, ignore_index=True), crs='EPSG:4326')

print(f"Prefectures: {len(prefecture)}")
print(f"Columns: {prefecture.columns.tolist()}")

# Print prefecture info
print("\n=== PREFECTURE DATA ===")
for _, row in prefecture.iterrows():
    iso = str(row.get('Okaiken_Prefectures_Table_ISO', '')).strip()
    name = str(row.get('Prefecture_Name', '')).strip()
    capital = str(row.get('Okaiken_Prefectures_Table_Capital', '')).strip()
    region = str(row.get('Okaiken_Prefectures_Table_Region', '')).strip()
    print(f"  {iso:6s} {name:30s}  capital={capital:20s}  region={region}")

# Metro stations (for interchange names)
metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro = gpd.read_file(metro_path)

# Shinkansen stations
shinkansen_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Harujima Shinkansen Stations Snapped.gpkg'
shinkansen = gpd.read_file(shinkansen_path)

# Rivers, peaks, lakes for additional naming
base_dir = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken'
rivers = gpd.read_file(os.path.join(base_dir, 'RIVERS NOT STALE.gpkg'))
peaks = gpd.read_file(os.path.join(base_dir, 'PEAKS NOT STALE.gpkg'))
lakes = gpd.read_file(os.path.join(base_dir, 'LAKES NOT STALE.gpkg'))

okami_chuo = Point(158.2398, -16.7422)

def dist_km(pt, geom):
    if geom.geom_type == 'Point':
        dx = (pt.x - geom.x) * 106.5
        dy = (pt.y - geom.y) * 111.0
        return (dx**2 + dy**2) ** 0.5
    else:
        from shapely.ops import nearest_points
        np = nearest_points(pt, geom)[1]
        dx = (pt.x - np.x) * 106.5
        dy = (pt.y - np.y) * 111.0
        return (dx**2 + dy**2) ** 0.5

# ============================================================
# BUILD SPATIAL INDEX FOR PREFECTURES
# ============================================================
# For each station, find which prefecture it's in
print("\n=== FINDING PREFECTURE FOR EACH STATION ===")

# Use spatial join
stations_with_pref = gpd.sjoin(stations, prefecture, how='left', predicate='within')
print(f"  Stations matched to prefecture: {stations_with_pref['Okaiken_Prefectures_Table_ISO'].notna().sum()}")
print(f"  Stations unmatched: {stations_with_pref['Okaiken_Prefectures_Table_ISO'].isna().sum()}")

# For unmatched stations, find nearest prefecture
unmatched = stations_with_pref[stations_with_pref['Okaiken_Prefectures_Table_ISO'].isna()]
if len(unmatched) > 0:
    print(f"\n  Unmatched stations — finding nearest prefecture:")
    for idx, row in unmatched.iterrows():
        pt = row.geometry
        best_d = float('inf')
        best_pref = None
        best_name = None
        best_capital = None
        for _, prow in prefecture.iterrows():
            d = dist_km(pt, prow.geometry)
            if d < best_d:
                best_d = d
                best_pref = str(prow.get('Okaiken_Prefectures_Table_ISO', '')).strip()
                best_name = str(prow.get('Prefecture_Name', '')).strip()
                best_capital = str(prow.get('Okaiken_Prefectures_Table_Capital', '')).strip()
        
        stations_with_pref.at[idx, 'Okaiken_Prefectures_Table_ISO'] = best_pref
        stations_with_pref.at[idx, 'Prefecture_Name'] = best_name
        stations_with_pref.at[idx, 'Okaiken_Prefectures_Table_Capital'] = best_capital
        if best_d > 5:
            print(f"    Station at ({pt.x:.4f},{pt.y:.4f}) -> {best_pref} {best_name} (d={best_d:.1f}km)")

# ============================================================
# NAMING STRATEGY
# ============================================================

HUB_NAMES = {
    'Okami Chuo': ('Okami Chuo', '大紙中央'),
    'Minami-Okami': ('Minami Okami', '南大紙'),
    'Imaichi-Meimon': ('Imaichi-Meimon', '今市明門'),
    'Okami-Tobe': ('Okami-Tobe', '岡見戸部'),
    'Tokuyama': ('Tokuyama', '徳山'),
    'Shin-Yamagata': ('Shin-Yamagata', '新山形'),
}

def get_metro_base_name(metro_str):
    if not metro_str:
        return None
    parts = metro_str.split(';')
    names = []
    for part in parts:
        part = part.strip()
        match = re.match(r'\w+\d+\s+(.+?)(?:\s*\(\w+\))?$', part)
        if match:
            name = match.group(1).strip()
            names.append(name)
    return names

# Track used names per line to avoid duplicates
used_names = defaultdict(set)
line_stations = defaultdict(list)  # line_name -> list of (idx, row, pref_data)

# First pass: collect all data
for idx, row in stations_with_pref.iterrows():
    line_name = str(row.get('line_name', '')).strip()
    line_stations[line_name].append((idx, row))

# Direction from Okami Chuo
def get_direction_from_chuo(pt):
    dx = pt.x - okami_chuo.x
    dy = pt.y - okami_chuo.y
    if abs(dx) > abs(dy):
        return 'Higashi' if dx > 0 else 'Nishi'
    else:
        return 'Minami' if dy < 0 else 'Kita'  # southern hemisphere: south = more negative lat

# Count stations per prefecture per line
pref_counts = defaultdict(lambda: defaultdict(int))  # line -> pref -> count
pref_station_indices = defaultdict(lambda: defaultdict(list))  # line -> pref -> [indices]

for line_name, stns in line_stations.items():
    for idx, row in stns:
        pref = str(row.get('Okaiken_Prefectures_Table_ISO', '')).strip()
        pref_counts[line_name][pref] += 1
        pref_station_indices[line_name][pref].append(idx)

# Naming
print("\n=== NAMING STATIONS ===\n")

for line_name, stns in line_stations.items():
    stns_sorted = sorted(stns, key=lambda x: int(x[1].get('sequence', 0)))
    
    for i, (idx, row) in enumerate(stns_sorted):
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        metro_ic = str(row.get('metro_interchange', '')).strip()
        shinkansen_ic = str(row.get('shinkansen_interchange', '')).strip()
        or_ic = str(row.get('or_interchange', '')).strip()
        is_hub = bool(row.get('is_hub', False))
        existing_name = str(row.get('name_en', '')).strip()
        
        # Skip if already properly named
        if existing_name and 'Station OR-' not in existing_name:
            used_names[line_name].add(existing_name)
            continue
        
        name_en = None
        name_jp = None
        
        # Priority 1: Shinkansen interchange
        if shinkansen_ic:
            if shinkansen_ic in HUB_NAMES:
                name_en, name_jp = HUB_NAMES[shinkansen_ic]
            else:
                name_en = shinkansen_ic
                name_jp = shinkansen_ic
        
        # Priority 2: Metro interchange
        if not name_en and metro_ic:
            metro_names = get_metro_base_name(metro_ic)
            if metro_names:
                for mn in metro_names:
                    if mn in ['Okami Chuo', 'Otemachi', 'Asahimachi Chuo']:
                        continue
                    name_en = mn
                    break
                if not name_en:
                    name_en = metro_names[0]
                # Get kanji from metro
                for _, mrow in metro.iterrows():
                    if str(mrow.get('name_en', '')).strip() == name_en:
                        name_jp = str(mrow.get('name_jp', '')).strip()
                        break
                if not name_jp:
                    name_jp = name_en
        
        # Priority 3: Use prefecture capital name
        if not name_en:
            pref_name = str(row.get('Prefecture_Name', '')).strip()
            pref_capital = str(row.get('Okaiken_Prefectures_Table_Capital', '')).strip()
            pref_iso = str(row.get('Okaiken_Prefectures_Table_ISO', '')).strip()
            
            # Count how many stations on this line are in this prefecture
            count_in_pref = pref_counts[line_name].get(pref_iso, 0)
            
            if count_in_pref == 1:
                # Only station in this prefecture on this line — use capital name
                name_en = pref_capital
                name_jp = pref_capital  # Will need kanji
            elif count_in_pref > 1:
                # Multiple stations in this prefecture — use capital + direction or number
                direction = get_direction_from_chuo(pt)
                
                # If this is the station closest to the capital, use just the capital name
                # Otherwise use capital + direction
                if i == 0 or count_in_pref <= 2:
                    name_en = pref_capital
                    name_jp = pref_capital
                else:
                    # Use direction suffix
                    dir_jp = {'Higashi': '東', 'Nishi': '西', 'Minami': '南', 'Kita': '北'}
                    name_en = f"{direction}-{pref_capital}"
                    name_jp = f"{dir_jp.get(direction, direction)}{pref_capital}"
        
        # Priority 4: Use nearest river/peak/lake
        if not name_en or name_en == 'Station OR-{}'.format(seq):
            best_d = 15
            best_feature = None
            best_kanji = None
            best_type = None
            
            for _, rrow in rivers.iterrows():
                if rrow.geometry:
                    d = dist_km(pt, rrow.geometry)
                    if d < best_d:
                        best_d = d
                        best_feature = str(rrow.get('name', '')).strip()
                        best_kanji = str(rrow.get('kanji', '')).strip()
                        best_type = 'river'
                        best_nearest_city = str(rrow.get('nearest_city', '')).strip()
            
            for _, prow in peaks.iterrows():
                if prow.geometry:
                    d = dist_km(pt, prow.geometry)
                    if d < best_d:
                        best_d = d
                        best_feature = str(prow.get('name', '')).strip()
                        best_kanji = str(prow.get('kanji', '')).strip()
                        best_type = 'peak'
                        best_nearest_city = str(prow.get('nearest_city', '')).strip()
            
            for _, lrow in lakes.iterrows():
                if lrow.geometry:
                    d = dist_km(pt, lrow.geometry)
                    if d < best_d:
                        best_d = d
                        best_feature = str(lrow.get('name', '')).strip()
                        best_kanji = str(lrow.get('kanji', '')).strip()
                        best_type = 'lake'
                        best_nearest_city = str(lrow.get('nearest_city', '')).strip()
            
            if best_feature:
                if best_type == 'river':
                    # Use river base name (remove -gawa/-kawa suffix)
                    base = best_feature.replace('-gawa', '').replace('-kawa', '')
                    name_en = base
                    if best_kanji:
                        name_jp = best_kanji.replace('川', '')
                    else:
                        name_jp = base
                elif best_type == 'peak':
                    name_en = best_feature
                    name_jp = best_kanji if best_kanji else best_feature
                elif best_type == 'lake':
                    # Use lake name without -ko suffix
                    base = best_feature.replace('-ko', '').replace('-ko', '')
                    name_en = base
                    if best_kanji:
                        name_jp = best_kanji.replace('湖', '')
                    else:
                        name_jp = base
                
                # Use nearest_city as fallback
                if not name_en and best_nearest_city:
                    name_en = best_nearest_city
                    name_jp = best_nearest_city
        
        # Priority 5: Use OR interchange to derive name
        if (not name_en or 'Station OR-' in str(name_en)) and or_ic:
            # Use the other line's name at this junction
            # Find the other line's station at this point
            for idx2, row2 in stations_with_pref.iterrows():
                name2 = str(row2.get('line_name', '')).strip()
                if name2 == line_name:
                    continue
                if dist_km(pt, row2.geometry) < 0.5:
                    other_name = str(row2.get('name_en', '')).strip()
                    if other_name and 'Station OR-' not in other_name:
                        name_en = other_name
                        name_jp = str(row2.get('name_jp', '')).strip()
                        break
        
        # Ensure no duplicates on the same line
        if name_en and name_en in used_names[line_name]:
            # Add direction suffix
            direction = get_direction_from_chuo(pt)
            dir_jp = {'Higashi': '東', 'Nishi': '西', 'Minami': '南', 'Kita': '北'}
            name_en = f"{direction}-{name_en}"
            if name_jp and name_jp not in [d for d in dir_jp.values()]:
                name_jp = f"{dir_jp.get(direction, direction)}{name_jp}"
        
        if name_en and 'Station OR-' not in str(name_en):
            stations_with_pref.at[idx, 'name_en'] = name_en
            if name_jp:
                stations_with_pref.at[idx, 'name_jp'] = name_jp
            used_names[line_name].add(name_en)

# Count remaining unnamed
unnamed = 0
for _, row in stations_with_pref.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Station OR-' in name or not name:
        unnamed += 1

print(f"  Named: {len(stations_with_pref) - unnamed}")
print(f"  Unnamed: {unnamed}")
print(f"  Total: {len(stations_with_pref)}")

# Print all stations
print("\n=== ALL OR STATIONS ===\n")
for line_name in sorted(stations_with_pref['line_name'].unique()):
    line_stns = stations_with_pref[stations_with_pref['line_name'] == line_name].sort_values('sequence')
    print(f"\n--- {line_name} ({len(line_stns)} stations) ---")
    for _, row in line_stns.iterrows():
        name = str(row.get('name_en', '')).strip()
        jp = str(row.get('name_jp', '')).strip()
        seq = int(row.get('sequence', 0))
        d = float(row.get('dist_from_chuo_km', 0))
        pref = str(row.get('Okaiken_Prefectures_Table_ISO', '')).strip()
        hub = '[HUB]' if bool(row.get('is_hub', False)) else ''
        print(f"  {seq:3d}. {name:35s}  {jp:20s}  d={d:6.1f}km  {pref:6s}  {hub}")

# Save
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5.gpkg'
# Drop the join columns we don't need
keep_cols = ['station_id', 'line_name', 'sequence', 'name_en', 'name_jp', 
             'dist_from_chuo_km', 'metro_interchange', 'shinkansen_interchange',
             'or_interchange', 'is_hub', 'geometry']
keep_cols = [c for c in keep_cols if c in stations_with_pref.columns]
stations_clean = stations_with_pref[keep_cols]
try:
    stations_clean.to_file(output_path, layer='OR Stations', driver='GPKG')
except:
    output_path = output_path.replace('v5', 'v5b')
    stations_clean.to_file(output_path, layer='OR Stations', driver='GPKG')

print(f"\nSaved to: {output_path}")
