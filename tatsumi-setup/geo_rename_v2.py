import geopandas as gpd
import sys, math, random
sys.stdout.reconfigure(encoding='utf-8')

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
    return pt.distance(geom) * 111.0

# Check OR station columns for municipality field
print(f"OR columns: {list(or_stations.columns)}")

# Find the municipality column name
mun_col = None
for col in or_stations.columns:
    if 'munic' in col.lower() or 'city' in col.lower() or 'town' in col.lower():
        mun_col = col
        break
if not mun_col:
    # Try 'name_en' as fallback — use the station name as the town reference
    mun_col = 'name_en'
    print(f"  No municipality column found, using station name as reference")
else:
    print(f"  Using municipality column: {mun_col}")

# Show sample municipalities
from collections import Counter
muns = [str(row.get(mun_col, '')).strip() for _, row in or_stations.iterrows()]
mun_counts = Counter(muns)
print(f"  Unique municipalities: {len(mun_counts)}")
print(f"  Top 10: {mun_counts.most_common(10)}")

# For each non-hub station, find nearby municipalities, lakes, rivers
print("\n=== RENAMING STATIONS TO GEOGRAPHIC NAMES ===\n")

random.seed(42)
used_names = set(stations['name_en'].tolist())
applied = 0

# Track which municipality names we've already used to avoid too many duplicates
used_mun_names = {}

for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    # 1. Check nearest OR station municipality
    min_or_d = 999
    nearest_or_mun = ''
    nearest_or_name = ''
    for _, orow in or_stations.iterrows():
        d = dist_km(pt, orow.geometry)
        if d < min_or_d:
            min_or_d = d
            nearest_or_mun = str(orow.get(mun_col, '')).strip()
            nearest_or_name = str(orow.get('name_en', '')).strip()
    
    # 2. Check nearest lake (looser threshold: 5km)
    min_lake_d = 999
    nearest_lake_name = ''
    nearest_lake_kanji = ''
    for _, lrow in lakes.iterrows():
        d = dist_to_geom_km(pt, lrow.geometry)
        if d < min_lake_d:
            min_lake_d = d
            nearest_lake_name = str(lrow.get('name', '')).strip()
            nearest_lake_kanji = str(lrow.get('kanji', '')).strip()
    
    # 3. Check nearest river (looser threshold: 2km)
    min_river_d = 999
    nearest_river_name = ''
    nearest_river_kanji = ''
    for _, rrow in rivers.iterrows():
        d = dist_to_geom_km(pt, rrow.geometry)
        if d < min_river_d:
            min_river_d = d
            nearest_river_name = str(rrow.get('name', '')).strip()
            nearest_river_kanji = str(rrow.get('kanji', '')).strip()
    
    # Decide what to rename to
    new_name = None
    new_kanji = None
    reason = ''
    
    # Priority: lake (closest) > river > municipality
    # But only if the current name is a "random" place name (not already geographic)
    
    # Skip if already renamed to a peak name (contains known peak kanji)
    # We'll check if the name was already changed in the previous run
    # by checking if it matches any peak name
    already_peak = False
    for _, prow in peaks.iterrows():
        peak_name = str(prow.get('name', '')).strip()
        if peak_name in name or name.startswith(peak_name):
            already_peak = True
            break
    if already_peak:
        continue
    
    # Lake: within 5km
    if min_lake_d < 5 and nearest_lake_name and nearest_lake_name not in name:
        # Use lake name with suffix
        # Real Japanese: Kasumigaura, Biwa, Inawashiro
        # Station names: {lake}-ko (lake), {lake}-guchi (entrance), {lake}-hama
        suffixes = ['-ko', '-guchi', '-hara', '-cho', '-machi']
        for suf in suffixes:
            candidate = nearest_lake_name + suf
            if candidate not in used_names:
                new_name = candidate
                new_kanji = nearest_lake_kanji + {'-ko': '湖', '-guchi': '口', '-hara': '原',
                           '-cho': '町', '-machi': '町'}[suf]
                reason = f"lake {nearest_lake_name} ({min_lake_d:.1f}km)"
                break
    
    # River: within 2km
    if not new_name and min_river_d < 2 and nearest_river_name and nearest_river_name not in name:
        # Use river name with suffix
        # Real Japanese: Tonegawa, Yoshinogawa, Kisogawa
        # Station names: {river}-gawa, {river}-bashi, {river}-kuchi
        suffixes = ['-gawa', '-bashi', '-kuchi', '-hara', '-no']
        for suf in suffixes:
            candidate = nearest_river_name + suf
            if candidate not in used_names:
                new_name = candidate
                new_kanji = nearest_river_kanji + {'-gawa': '川', '-bashi': '橋',
                           '-kuchi': '口', '-hara': '原', '-no': '野'}[suf]
                reason = f"river {nearest_river_name} ({min_river_d:.1f}km)"
                break
    
    # Municipality: within 3km
    if not new_name and min_or_d < 3 and nearest_or_mun and nearest_or_mun != 'Okami':
        # Don't use the exact municipality name if it's already an OR station name
        # Use -shi (city) or Hon- (main) prefix
        # Alternate between -shi and Hon- patterns
        
        # Check how many times we've used this municipality
        use_count = used_mun_names.get(nearest_or_mun, 0)
        
        if use_count == 0:
            # First use: try {mun}-shi
            candidate = f"{nearest_or_mun}-shi"
            if candidate not in used_names:
                new_name = candidate
                new_kanji = None  # Will need to set kanji
                reason = f"municipality {nearest_or_mun} ({min_or_d:.1f}km) -> -shi"
                used_mun_names[nearest_or_mun] = 1
        elif use_count == 1:
            # Second use: try Hon-{mun}
            candidate = f"Hon-{nearest_or_mun}"
            if candidate not in used_names:
                new_name = candidate
                new_kanji = None
                reason = f"municipality {nearest_or_mun} ({min_or_d:.1f}km) -> Hon-"
                used_mun_names[nearest_or_mun] = 2
        else:
            # Third+ use: try {mun}-{suffix}
            suffixes = ['-cho', '-machi', '-hara', '-no', '-kita', '-minami', '-nishi', '-higashi']
            for suf in suffixes:
                candidate = nearest_or_mun + suf
                if candidate not in used_names:
                    new_name = candidate
                    new_kanji = None
                    reason = f"municipality {nearest_or_mun} ({min_or_d:.1f}km) -> {suf}"
                    used_mun_names[nearest_or_mun] = use_count + 1
                    break
    
    if new_name:
        used_names.add(new_name)
        stations.at[idx, 'name_en'] = new_name
        if new_kanji:
            stations.at[idx, 'name_jp'] = new_kanji
        applied += 1
        print(f"  {line:45s} s{seq:02d}  {name:25s} -> {new_name:25s}  ({reason})")

print(f"\n  Applied {applied} geographic renames")
print(f"  Total unique names: {len(stations['name_en'].unique())}")

# Check for duplicates
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
print(f"  Duplicates: {len(dups)}")
for n, c in dups.items():
    rows = stations[stations['name_en'] == n]
    import math
    pts = [(r, r.geometry) for _, r in rows.iterrows()]
    d = dist_km(pts[0][1], pts[1][1])
    print(f"    {n} ({c}x, {d:.2f}km apart)")

stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\n  Saved to {stations_path}")
