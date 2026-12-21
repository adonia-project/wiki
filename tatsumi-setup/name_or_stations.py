import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
from shapely.ops import nearest_points
from collections import defaultdict
import sys, os, re, random
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# LOAD ALL DATA
# ============================================================

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# OR stations
stations = gpd.read_file(os.path.join(base, 'OR Railways', 'OR Stations v4.gpkg'), layer='OR Stations')

# Metro stations (for interchange naming)
metro = gpd.read_file(os.path.join(base, 'Non OR Railways of Okaiken', '00_OKAMI METRO STATIOND.gpkg'))

# Shinkansen stations
shinkansen = gpd.read_file(os.path.join(base, 'Harujima Shinkansen Stations Snapped.gpkg'))

# Rivers
rivers = gpd.read_file(os.path.join(base, 'Non OR Railways of Okaiken', 'RIVERS NOT STALE.gpkg'))

# Peaks (mountains)
peaks = gpd.read_file(os.path.join(base, 'Non OR Railways of Okaiken', 'PEAKS NOT STALE.gpkg'))

# Lakes
lakes = gpd.read_file(os.path.join(base, 'Non OR Railways of Okaiken', 'LAKES NOT STALE.gpkg'))

# Prefectures (for region/city info)
pref_dir = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\OKAIKEN PREFECTURES'
pref_files = sorted([f for f in os.listdir(pref_dir) if f.endswith('.gpkg')])
prefecture = gpd.GeoDataFrame()
for f in pref_files:
    gdf = gpd.read_file(os.path.join(pref_dir, f))
    prefecture = gpd.GeoDataFrame(pd.concat([prefecture, gdf], ignore_index=True)) if len(prefecture) else gdf

# Wards/municipalities
wards = gpd.read_file(os.path.join(base, 'Non OR Railways of Okaiken', '00_OKAMI_WARDS.gpkg'))

import pandas as pd

okami_chuo = Point(158.2398, -16.7422)

def dist_km(pt1, geom):
    """Distance from a Point to any geometry (Point, LineString, Polygon) in km."""
    if geom.geom_type == 'Point':
        dx = (pt1.x - geom.x) * 106.5
        dy = (pt1.y - geom.y) * 111.0
        return (dx**2 + dy**2) ** 0.5
    else:
        # For LineString/Polygon, use nearest point
        np = nearest_points(pt1, geom)[1]
        dx = (pt1.x - np.x) * 106.5
        dy = (pt1.y - np.y) * 111.0
        return (dx**2 + dy**2) ** 0.5

# ============================================================
# BUILD LOOKUP: For each OR station, find nearby features
# ============================================================

def find_nearest_features(pt, max_dist_km=8):
    """Find nearest river, peak, lake, and town to a point."""
    result = {
        'river': None, 'river_kanji': None, 'river_dist': None,
        'peak': None, 'peak_kanji': None, 'peak_dist': None,
        'lake': None, 'lake_kanji': None, 'lake_dist': None,
        'prefecture': None, 'nearest_city': None,
    }
    
    # Nearest river
    best_d = max_dist_km
    for _, row in rivers.iterrows():
        if row.geometry:
            d = dist_km(pt, row.geometry)
            if d < best_d:
                best_d = d
                result['river'] = str(row.get('name', '')).strip()
                result['river_kanji'] = str(row.get('kanji', '')).strip()
                result['river_dist'] = d
                result['nearest_city'] = str(row.get('nearest_city', '')).strip()
    
    # Nearest peak
    best_d = max_dist_km
    for _, row in peaks.iterrows():
        if row.geometry:
            d = dist_km(pt, row.geometry)
            if d < best_d:
                best_d = d
                result['peak'] = str(row.get('name', '')).strip()
                result['peak_kanji'] = str(row.get('kanji', '')).strip()
                result['peak_dist'] = d
    
    # Nearest lake
    best_d = max_dist_km
    for _, row in lakes.iterrows():
        if row.geometry:
            d = dist_km(pt, row.geometry)
            if d < best_d:
                best_d = d
                result['lake'] = str(row.get('name', '')).strip()
                result['lake_kanji'] = str(row.get('kanji', '')).strip()
                result['lake_dist'] = d
    
    # Prefecture
    for _, row in prefecture.iterrows():
        if row.geometry and row.geometry.contains(pt):
            result['prefecture'] = str(row.get('Okaiken_Prefectures_Table_ISO', '')).strip()
            break
    
    return result

# ============================================================
# NAMING STRATEGY
# ============================================================

# Directional suffixes in Japanese
DIRECTIONS = {
    'Higashi': ('東', 'East'),
    'Nishi': ('西', 'West'),
    'Minami': ('南', 'South'),
    'Kita': ('北', 'North'),
    'Shin': ('新', 'New'),
}

# Suffixes for station names
SUFFIXES_EN = ['-cho', '-machi', '-gawa', '-yama', '-ko', '-higashi', '-nishi', '-minami', '-kita']
SUFFIXES_JP = ['町', '川', '山', '湖', '東', '西', '南', '北', '駅']

# Common Japanese place name components for generating names
PLACE_COMPONENTS = [
    ('hara', '原', 'field'), ('no', '野', 'field'), ('da', '田', 'rice field'),
    ('mura', '村', 'village'), ('sato', '里', 'village'), ('oka', '岡', 'hill'),
    ('saki', '崎', 'cape'), ('hama', '浜', 'beach'), ('ishi', '石', 'stone'),
    ('ki', '木', 'tree'), ('mori', '森', 'forest'), ('tani', '谷', 'valley'),
    ('sawa', '沢', 'marsh'), ('numa', '沼', 'pond'), ('bashi', '橋', 'bridge'),
    ('dori', '通', 'street'), ('kawa', '川', 'river'), ('yama', '山', 'mountain'),
]

# Reserved names for hub stations (based on Shinkansen/metro interchanges)
HUB_NAMES = {
    'Okami Chuo': ('Okami Chuo', '大紙中央'),
    'Minami-Okami': ('Minami Okami', '南大紙'),
    'Imaichi-Meimon': ('Imaichi-Meimon', '今市明門'),
    'Okami-Tobe': ('Okami-Tobe', '岡見戸部'),
    'Tokuyama': ('Tokuyama', '徳山'),
    'Shin-Yamagata': ('Shin-Yamagata', '新山形'),
}

# Metro station names to use for interchange stations
# Extract the base name from metro station names
def get_metro_base_name(metro_str):
    """Extract the base name from a metro interchange string."""
    if not metro_str:
        return None
    # Format: "M19 Otemachi (M); M20 Okami Chuo (M); ..."
    parts = metro_str.split(';')
    names = []
    for part in parts:
        part = part.strip()
        # Extract station name (after the code)
        match = re.match(r'\w+\d+\s+(.+?)(?:\s*\(\w+\))?$', part)
        if match:
            name = match.group(1).strip()
            names.append(name)
    return names

# Build a name for each station
print("=== NAMING OR STATIONS ===\n")

# First pass: name hub stations (with metro/Shinkansen interchanges)
named = {}  # station_id -> (name_en, name_jp)
used_names = defaultdict(set)  # line_name -> set of used names (to avoid duplicates)

for idx, row in stations.iterrows():
    line_name = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    pt = row.geometry
    metro_ic = str(row.get('metro_interchange', '')).strip()
    shinkansen_ic = str(row.get('shinkansen_interchange', '')).strip()
    or_ic = str(row.get('or_interchange', '')).strip()
    is_hub = bool(row.get('is_hub', False))
    
    name_en = None
    name_jp = None
    
    # Priority 1: Shinkansen interchange — use Shinkansen station name
    if shinkansen_ic:
        if shinkansen_ic in HUB_NAMES:
            name_en, name_jp = HUB_NAMES[shinkansen_ic]
        else:
            name_en = shinkansen_ic
            # Generate kanji from the name
            name_jp = shinkansen_ic  # Will be improved later
    
    # Priority 2: Metro interchange — use the most prominent metro station name
    if not name_en and metro_ic:
        metro_names = get_metro_base_name(metro_ic)
        if metro_names:
            # Pick the most distinctive name (not a direction or generic name)
            for mn in metro_names:
                # Skip generic names like "Otemachi" if there's a better one
                if mn in ['Okami Chuo', 'Otemachi', 'Asahimachi Chuo']:
                    continue
                name_en = mn
                break
            if not name_en:
                name_en = metro_names[0]
            # Get kanji from the metro station
            for _, mrow in metro.iterrows():
                if str(mrow.get('name_en', '')).strip() == name_en:
                    name_jp = str(mrow.get('name_jp', '')).strip()
                    break
            if not name_jp:
                name_jp = name_en
    
    # Priority 3: OR interchange — use a shared name based on the area
    if not name_en and or_ic:
        # Find the nearest city or geographic feature
        features = find_nearest_features(pt, max_dist_km=5)
        if features['nearest_city']:
            name_en = features['nearest_city']
            name_jp = name_en  # Will be improved
        elif features['river']:
            name_en = features['river'].replace('-gawa', '').replace('-kawa', '')
            name_jp = features['river_kanji'].replace('川', '') if features['river_kanji'] else name_en
        elif features['peak']:
            name_en = features['peak']
            name_jp = features['peak_kanji'] if features['peak_kanji'] else name_en
    
    # Priority 4: Non-hub stations — use nearby geographic features
    if not name_en:
        features = find_nearest_features(pt, max_dist_km=8)
        
        # Decide what to name it after
        if features['river'] and features['river_dist'] is not None and features['river_dist'] < 3:
            # Near a river — use river name
            river_base = features['river'].replace('-gawa', '').replace('-kawa', '')
            river_kanji = features['river_kanji'].replace('川', '') if features['river_kanji'] else river_base
            name_en = river_base
            name_jp = river_kanji
        elif features['peak'] and features['peak_dist'] is not None and features['peak_dist'] < 5:
            # Near a mountain — use mountain name
            name_en = features['peak']
            name_jp = features['peak_kanji'] if features['peak_kanji'] else name_en
        elif features['lake'] and features['lake_dist'] is not None and features['lake_dist'] < 3:
            # Near a lake — use lake name
            lake_base = features['lake'].replace('-ko', '').replace('-numa', '')
            lake_kanji = features['lake_kanji'].replace('湖', '').replace('沼', '') if features['lake_kanji'] else lake_base
            name_en = lake_base
            name_jp = lake_kanji
        elif features['nearest_city']:
            # Use the nearest city name
            name_en = features['nearest_city']
            name_jp = name_en  # Will be improved
        else:
            # Fallback: use coordinates
            name_en = f"Station {line_name.split()[0]}-{seq:02d}"
            name_jp = name_en
    
    # Check for duplicates on the same line
    if name_en in used_names[line_name]:
        # Add a directional suffix based on position relative to Okami Chuo
        d = dist_km(pt, okami_chuo)
        # Find the direction from Okami Chuo
        dx = pt.x - okami_chuo.x
        dy = pt.y - okami_chuo.y
        if abs(dx) > abs(dy):
            if dx > 0:
                suffix_en, suffix_jp = 'Higashi', '東'
            else:
                suffix_en, suffix_jp = 'Nishi', '西'
        else:
            if dy > 0:
                suffix_en, suffix_jp = 'Minami', '南'
            else:
                suffix_en, suffix_jp = 'Kita', '北'
        
        name_en = f"{name_en}-{suffix_en}"
        name_jp = f"{name_jp}{suffix_jp}"
    
    used_names[line_name].add(name_en)
    named[idx] = (name_en, name_jp)

# ============================================================
# GENERATE KANJI FOR STATIONS THAT DON'T HAVE IT
# ============================================================

# For stations where name_jp is still just the English name,
# try to find the kanji from the geographic data
print("=== FIXING KANJI ===\n")

kanji_fixes = 0
for idx, row in stations.iterrows():
    if idx not in named:
        continue
    name_en, name_jp = named[idx]
    
    # Check if name_jp is still English (no CJK characters)
    has_cjk = any(ord(c) > 0x3000 for c in name_jp)
    if has_cjk:
        continue
    
    # Try to find kanji from rivers
    for _, rrow in rivers.iterrows():
        rname = str(rrow.get('name', '')).strip()
        rkanji = str(rrow.get('kanji', '')).strip()
        if rname and rkanji and name_en.lower() in rname.lower():
            # Extract the matching part
            base = rkanji.replace('川', '').replace('沼', '').replace('湖', '')
            if base:
                named[idx] = (name_en, base)
                kanji_fixes += 1
                break
    
    if named[idx][1] == name_en:
        # Try peaks
        for _, prow in peaks.iterrows():
            pname = str(prow.get('name', '')).strip()
            pkanji = str(prow.get('kanji', '')).strip()
            if pname and pkanji and name_en.lower() in pname.lower():
                named[idx] = (name_en, pkanji)
                kanji_fixes += 1
                break
    
    if named[idx][1] == name_en:
        # Try lakes
        for _, lrow in lakes.iterrows():
            lname = str(lrow.get('name', '')).strip()
            lkanji = str(lrow.get('kanji', '')).strip()
            if lname and lkanji and name_en.lower() in lname.lower():
                base = lkanji.replace('湖', '').replace('沼', '')
                if base:
                    named[idx] = (name_en, base)
                    kanji_fixes += 1
                    break

print(f"  Fixed {kanji_fixes} kanji names")

# ============================================================
# UPDATE THE GEODATAFRAME
# ============================================================

stations['name_en'] = ''
stations['name_jp'] = ''

for idx in named:
    name_en, name_jp = named[idx]
    stations.at[idx, 'name_en'] = name_en
    stations.at[idx, 'name_jp'] = name_jp

# ============================================================
# PRINT ALL STATIONS
# ============================================================

print("\n=== ALL OR STATIONS ===\n")
for line_name in sorted(stations['line_name'].unique()):
    line_stns = stations[stations['line_name'] == line_name].sort_values('sequence')
    print(f"\n--- {line_name} ({len(line_stns)} stations) ---")
    for _, row in line_stns.iterrows():
        seq = int(row['sequence'])
        name_en = row['name_en']
        name_jp = row['name_jp']
        d = row['dist_from_chuo_km']
        hub = ' [HUB]' if row.get('is_hub', False) else ''
        metro = row.get('metro_interchange', '')
        shinkansen = row.get('shinkansen_interchange', '')
        or_ic = row.get('or_interchange', '')
        ic_info = ''
        if shinkansen:
            ic_info += f' [SHINK: {shinkansen}]'
        if metro:
            ic_info += f' [METRO]'
        if or_ic:
            ic_info += f' [OR: {or_ic}]'
        print(f"  {seq:3d}. {name_en:30s}  {name_jp:15s}  d={d:5.1f}km{hub}{ic_info}")

# ============================================================
# SAVE
# ============================================================

output_path = os.path.join(base, 'OR Railways', 'OR Stations v5.gpkg')
stations.to_file(output_path, layer='OR Stations', driver='GPKG')
print(f"\n\nSaved to: {output_path}")
print(f"  {len(stations)} stations")
