import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
from shapely.ops import nearest_points
from collections import defaultdict
import sys, os, re
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# LOAD OR STATIONS
# ============================================================
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v4.gpkg'
stations = gpd.read_file(stations_path, layer='OR Stations')
print(f"Loaded {len(stations)} OR stations")

# ============================================================
# LOAD ALL MUNICIPAL BOUNDARIES (OKMUN_ files)
# ============================================================
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE'
muni_frames = []
for f in os.listdir(base):
    if f.startswith('OKMUN_') and f.endswith('.gpkg'):
        path = os.path.join(base, f)
        try:
            gdf = gpd.read_file(path)
            muni_frames.append(gdf)
        except Exception as e:
            print(f"  Error loading {f}: {e}")

municipalities = pd.concat(muni_frames, ignore_index=True)
municipalities = gpd.GeoDataFrame(pd.concat(muni_frames, ignore_index=True), crs=muni_frames[0].crs)
print(f"Loaded {len(municipalities)} municipalities across {len(muni_frames)} prefecture files")
print(f"  CRS: {municipalities.crs}")
print(f"  Columns: {municipalities.columns.tolist()}")

# Reproject to EPSG:4326 if needed
if municipalities.crs != 'EPSG:4326':
    municipalities = municipalities.to_crs('EPSG:4326')
    print(f"  Reprojected to EPSG:4326")

# Show sample
print("\n  Sample municipalities:")
for _, row in municipalities.head(5).iterrows():
    name = str(row.get('Name', '')).strip()
    pref = str(row.get('Prefecture_Name', '')).strip()
    iso = str(row.get('Okaiken_Prefectures_Table_ISO', '')).strip()
    pop = row.get('Okaiken_Cities_Table_Population', 0)
    print(f"    {iso}  {pref:20s}  {name:20s}  pop={pop}")

# ============================================================
# LOAD METRO STATIONS (for interchange naming)
# ============================================================
metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro = gpd.read_file(metro_path)
print(f"\nLoaded {len(metro)} metro stations")

# ============================================================
# LOAD SHINKANSEN STATIONS
# ============================================================
shinkansen_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Harujima Shinkansen Stations Snapped.gpkg'
shinkansen = gpd.read_file(shinkansen_path)
print(f"Loaded {len(shinkansen)} Shinkansen stations")

# ============================================================
# LOAD RIVERS, PEAKS, LAKES (for additional naming)
# ============================================================
geo_base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\OKAIKEN PHYSICAL MAP'

rivers_path = os.path.join(geo_base, 'OKAIKEN_RIVERS_NAMED.gpkg')
rivers = gpd.read_file(rivers_path)
print(f"Loaded {len(rivers)} rivers")

peaks_path = os.path.join(geo_base, 'ALL_NAMED_PEAKS_WGS84.gpkg')
peaks = gpd.read_file(peaks_path)
print(f"Loaded {len(peaks)} peaks")

lakes_path = os.path.join(geo_base, 'OKAIKEN_LAKES_NAMED.gpkg')
lakes = gpd.read_file(lakes_path)
print(f"Loaded {len(lakes)} lakes")

# Ensure all in EPSG:4326
for gdf in [rivers, peaks, lakes, shinkansen]:
    if gdf.crs and gdf.crs != 'EPSG:4326':
        gdf.to_crs('EPSG:4326', inplace=True)

okami_chuo = Point(158.2398, -16.7422)

def dist_km(pt1, geom):
    if geom.geom_type == 'Point':
        dx = (pt1.x - geom.x) * 106.5
        dy = (pt1.y - geom.y) * 111.0
        return (dx**2 + dy**2) ** 0.5
    else:
        np = nearest_points(pt1, geom)[1]
        dx = (pt1.x - np.x) * 106.5
        dy = (pt1.y - np.y) * 111.0
        return (dx**2 + dy**2) ** 0.5

# ============================================================
# FOR EACH STATION: Find containing municipality
# ============================================================
print("\n=== FINDING MUNICIPALITY FOR EACH STATION ===\n")

station_muni = []  # (idx, muni_name, pref_name, iso, pop)
matched = 0
unmatched = 0

for idx, row in stations.iterrows():
    pt = row.geometry
    
    # Find which municipality contains this point
    containing = municipalities[municipalities.geometry.contains(pt)]
    
    if len(containing) > 0:
        muni = containing.iloc[0]
        muni_name = str(muni.get('Name', '')).strip()
        pref_name = str(muni.get('Prefecture_Name', '')).strip()
        iso = str(muni.get('Okaiken_Prefectures_Table_ISO', '')).strip()
        pop = muni.get('Okaiken_Cities_Table_Population', 0)
        station_muni.append((idx, muni_name, pref_name, iso, pop))
        matched += 1
    else:
        # Find nearest municipality
        best_d = float('inf')
        best_muni = None
        for _, mrow in municipalities.iterrows():
            if mrow.geometry:
                d = dist_km(pt, mrow.geometry)
                if d < best_d:
                    best_d = d
                    best_muni = mrow
        
        if best_muni is not None:
            muni_name = str(best_muni.get('Name', '')).strip()
            pref_name = str(best_muni.get('Prefecture_Name', '')).strip()
            iso = str(best_muni.get('Okaiken_Prefectures_Table_ISO', '')).strip()
            pop = best_muni.get('Okaiken_Cities_Table_Population', 0)
            station_muni.append((idx, muni_name, pref_name, iso, pop))
            unmatched += 1
        else:
            station_muni.append((idx, '', '', '', 0))
            unmatched += 1

print(f"  Matched by containment: {matched}")
print(f"  Matched by nearest: {unmatched}")
print(f"  Total: {len(station_muni)}")

# Show sample
print("\n  Sample station -> municipality:")
for i in range(0, min(20, len(station_muni))):
    idx, muni, pref, iso, pop = station_muni[i]
    row = stations.iloc[idx]
    print(f"    {str(row.get('line_name','')):30s} s{int(row.get('sequence',0)):02d}  ->  {iso} {pref:20s} / {muni:20s}  pop={pop}")

# ============================================================
# NAMING STRATEGY
# ============================================================
# For each station:
# 1. If it's a hub with metro/Shinkansen interchange → use the metro/Shinkansen name
# 2. If it's in a municipality → use the municipality name
# 3. If multiple stations share the same municipality → add direction suffix
# 4. If near a river/mountain/lake → use that as an alternative name
# 5. Ensure unique names per line

# Hub names (from metro/Shinkansen interchanges)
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
used_names_per_line = defaultdict(set)
used_names_global = set()

# First pass: assign names
print("\n=== NAMING STATIONS ===\n")

for i, (idx, muni_name, pref_name, iso, pop) in enumerate(station_muni):
    row = stations.iloc[idx]
    line_name = str(row.get('line_name', '')).strip()
    pt = row.geometry
    metro_ic = str(row.get('metro_interchange', '')).strip()
    shinkansen_ic = str(row.get('shinkansen_interchange', '')).strip()
    or_ic = str(row.get('or_interchange', '')).strip()
    is_hub = bool(row.get('is_hub', False))
    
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
            for _, mrow in metro.iterrows():
                if str(mrow.get('name_en', '')).strip() == name_en:
                    name_jp = str(mrow.get('name_jp', '')).strip()
                    break
            if not name_jp:
                name_jp = name_en
    
    # Priority 3: Municipality name
    if not name_en and muni_name:
        name_en = muni_name
        name_jp = None  # Will need to generate kanji
    
    # Priority 4: Nearest river
    if not name_en:
        best_d = 5
        for _, rrow in rivers.iterrows():
            if rrow.geometry:
                d = dist_km(pt, rrow.geometry)
                if d < best_d:
                    best_d = d
                    rname = str(rrow.get('name', '')).strip()
                    rkanji = str(rrow.get('kanji', '')).strip()
                    name_en = rname.replace('-gawa', '').replace('-kawa', '') if rname else None
                    name_jp = rkanji.replace('川', '') if rkanji else name_en
    
    # Priority 5: Nearest peak
    if not name_en:
        best_d = 8
        for _, prow in peaks.iterrows():
            if prow.geometry:
                d = dist_km(pt, prow.geometry)
                if d < best_d:
                    best_d = d
                    pname = str(prow.get('name', '')).strip()
                    pkanji = str(prow.get('kanji', '')).strip()
                    name_en = pname
                    name_jp = pkanji if pkanji else name_en
    
    # Priority 6: Nearest lake
    if not name_en:
        best_d = 5
        for _, lrow in lakes.iterrows():
            if lrow.geometry:
                d = dist_km(pt, lrow.geometry)
                if d < best_d:
                    best_d = d
                    lname = str(lrow.get('name', '')).strip()
                    lkanji = str(lrow.get('kanji', '')).strip()
                    name_en = lname
                    name_jp = lkanji if lkanji else name_en
    
    # Fallback: use prefecture capital
    if not name_en and pref_name:
        name_en = pref_name.replace(' Prefecture', '').replace(' Metropolis', '')
        name_jp = None
    
    # Fallback: Unknown
    if not name_en:
        name_en = f"Station {i+1}"
        name_jp = None
    
    # Handle duplicate names on same line
    base_name = name_en
    suffix = 1
    while name_en in used_names_per_line[line_name]:
        suffix += 1
        # Try directional suffix
        if suffix == 2:
            name_en = f"Kita-{base_name}" if pt.y > okami_chuo.y else f"Minami-{base_name}"
        elif suffix == 3:
            name_en = f"Higashi-{base_name}" if pt.x > okami_chuo.x else f"Nishi-{base_name}"
        elif suffix == 4:
            name_en = f"{base_name}-Minami"
        elif suffix == 5:
            name_en = f"{base_name}-Kita"
        elif suffix == 6:
            name_en = f"{base_name}-Higashi"
        elif suffix == 7:
            name_en = f"{base_name}-Nishi"
        else:
            name_en = f"{base_name}-{suffix}"
    
    used_names_per_line[line_name].add(name_en)
    
    stations.at[idx, 'name_en'] = name_en
    if name_jp:
        stations.at[idx, 'name_jp'] = name_jp
    stations.at[idx, 'municipality'] = muni_name
    stations.at[idx, 'prefecture'] = pref_name
    stations.at[idx, 'prefecture_iso'] = iso

# ============================================================
# GENERATE KANJI FOR STATIONS THAT DON'T HAVE IT
# ============================================================
print("\n=== GENERATING KANJI ===\n")

# For stations with municipality names but no kanji, try to find kanji from the municipal data
# or from the prefecture name
for idx, row in stations.iterrows():
    name_jp = str(row.get('name_jp', '')).strip()
    if name_jp and name_jp != 'nan':
        continue
    
    name_en = str(row.get('name_en', '')).strip()
    muni = str(row.get('municipality', '')).strip()
    pref = str(row.get('prefecture', '')).strip()
    
    # Try to find kanji from metro stations with this name
    found_kanji = None
    for _, mrow in metro.iterrows():
        if str(mrow.get('name_en', '')).strip() == name_en:
            found_kanji = str(mrow.get('name_jp', '')).strip()
            break
    
    if not found_kanji:
        # Try to find from Shinkansen
        for _, srow in shinkansen.iterrows():
            if str(srow.get('Name', '')).strip() == name_en:
                found_kanji = str(srow.get('Name', '')).strip()
                break
    
    if not found_kanji:
        # Use the name as-is (romaji)
        found_kanji = name_en
    
    stations.at[idx, 'name_jp'] = found_kanji

# Count
named = 0
unnamed = 0
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name and 'Station ' not in name:
        named += 1
    else:
        unnamed += 1

print(f"  Named: {named}")
print(f"  Unnamed: {unnamed}")

# ============================================================
# PRINT ALL STATIONS
# ============================================================
print("\n=== ALL OR STATIONS ===\n")

for line_name in sorted(stations['line_name'].unique()):
    line_stations = stations[stations['line_name'] == line_name].sort_values('sequence')
    print(f"\n--- {line_name} ({len(line_stations)} stations) ---")
    for _, row in line_stations.iterrows():
        seq = int(row.get('sequence', 0))
        name_en = str(row.get('name_en', '')).strip()
        name_jp = str(row.get('name_jp', '')).strip()
        d = float(row.get('dist_from_chuo_km', 0))
        muni = str(row.get('municipality', '')).strip()
        iso = str(row.get('prefecture_iso', '')).strip()
        is_hub = bool(row.get('is_hub', False))
        hub_str = ' [HUB]' if is_hub else ''
        print(f"  {seq:3d}. {name_en:35s} {name_jp:20s}  d={d:6.1f}km  {iso}  {muni:20s}{hub_str}")

# ============================================================
# SAVE
# ============================================================
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5.gpkg'
if os.path.exists(output_path):
    try:
        os.remove(output_path)
    except:
        output_path = output_path.replace('v5', 'v5b')

stations.to_file(output_path, layer='OR Stations', driver='GPKG')
print(f"\nSaved to: {output_path}")
print(f"  {len(stations)} stations")
