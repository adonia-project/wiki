import geopandas as gpd
import pandas as pd
import sys, math, random
from shapely.geometry import Point
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

random.seed(77)

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path)
muni = gpd.read_file(muni_gpkg)

# Build municipality lookup
muni_geoms = [(row['Name'], row.geometry) for _, row in muni.iterrows()]

def get_muni(pt):
    for mname, mgeom in muni_geoms:
        if pt.within(mgeom) or pt.touches(mgeom):
            return mname
    return 'Unknown'

# ============================================================
# 1. DEDUPLICATE
# ============================================================

print("=== DEDUPLICATION ===")
before = len(stations)

# Remove duplicate station_ids (keep first)
stations = stations.drop_duplicates(subset='station_id', keep='first')

# Remove duplicate name_en + line_code (keep first)
stations = stations.drop_duplicates(subset=['name_en', 'line_code'], keep='first')

# Remove stations at nearly identical positions on the same line
dupes_to_remove = []
for lc in stations['line_code'].astype(str).str.strip().unique():
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    indices = list(line_st.index)
    for i in range(len(indices) - 1):
        idx1 = indices[i]
        idx2 = indices[i + 1]
        d = stations.loc[idx1, 'geometry'].distance(stations.loc[idx2, 'geometry'])
        if d < 0.0015:  # ~150m
            name1 = stations.loc[idx1, 'name_en']
            name2 = stations.loc[idx2, 'name_en']
            # Keep the one that looks more like an original name
            if 'Intersection' in str(name1) and 'Intersection' not in str(name2):
                dupes_to_remove.append(idx1)
                print(f"  DUP: {name1} <-> {name2} on line {lc} -> keep {name2}")
            elif 'Intersection' in str(name2) and 'Intersection' not in str(name1):
                dupes_to_remove.append(idx2)
                print(f"  DUP: {name1} <-> {name2} on line {lc} -> keep {name1}")
            else:
                dupes_to_remove.append(idx2)
                print(f"  DUP: {name1} <-> {name2} on line {lc} -> keep {name1}")

stations = stations.drop(dupes_to_remove).reset_index(drop=True)
print(f"Removed {before - len(stations)} duplicates, {len(stations)} remaining")

# ============================================================
# 2. FIX DIRECTION NAMES
# ============================================================

print("\n=== DIRECTION NAME FIX ===")

# For each line, get the geographic extent (min/max lat/lon)
line_extents = {}
for _, row in lines.iterrows():
    lc = str(row['letter code']).strip()
    bounds = row.geometry.bounds  # (minx, miny, maxx, maxy)
    line_extents[lc] = bounds

direction_map = {
    'Higashi': ('east', 'lon', 'max'), 'Nishi': ('west', 'lon', 'min'),
    'Minami': ('south', 'lat', 'min'), 'Kita': ('north', 'lat', 'max'),
    'Kami': ('upper/north', 'lat', 'max'), 'Shimo': ('lower/south', 'lat', 'min'),
}

fixes = 0
for idx, row in stations.iterrows():
    name_en = str(row.get('name_en', ''))
    name_jp = str(row.get('name_jp', ''))
    lc = str(row.get('line_code', '')).strip()
    pt = row.geometry

    # Check for directional prefixes
    for prefix, (direction, axis, extreme) in direction_map.items():
        if name_en.startswith(prefix + '-'):
            # Find the base name (without prefix)
            base_name = name_en[len(prefix)+1:]
            base_jp = name_jp  # will need to strip kanji prefix

            # Find the base station on the same line (same base name, no direction prefix)
            line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
            base_stations = line_st[
                (line_st['name_en'].str.strip() == base_name) |
                (line_st['name_en'].str.strip().str.endswith(base_name))
            ]

            if len(base_stations) > 0:
                base_pt = base_stations.iloc[0].geometry
                # Check if the direction makes sense
                if axis == 'lon':
                    if extreme == 'max' and pt.x < base_pt.x:
                        # Named "east" but is WEST of base — fix
                        new_prefix = 'Nishi'
                        new_jp_prefix = '西'
                        old_jp_prefix = '東'
                    elif extreme == 'min' and pt.x > base_pt.x:
                        new_prefix = 'Higashi'
                        new_jp_prefix = '東'
                        old_jp_prefix = '西'
                    else:
                        continue
                else:  # lat
                    if extreme == 'max' and pt.y < base_pt.y:
                        # Named "north" but is SOUTH of base — fix
                        new_prefix = 'Minami'
                        new_jp_prefix = '南'
                        old_jp_prefix = '北'
                    elif extreme == 'min' and pt.y > base_pt.y:
                        new_prefix = 'Kita'
                        new_jp_prefix = '北'
                        old_jp_prefix = '南'
                    else:
                        continue

                new_name_en = new_prefix + '-' + base_name
                new_name_jp = name_jp.replace(old_jp_prefix, new_jp_prefix, 1)
                stations.at[idx, 'name_en'] = new_name_en
                stations.at[idx, 'name_jp'] = new_name_jp
                print(f"  FIX: {name_en} -> {new_name_en} (was {prefix} of {base_name}, now {new_prefix})")
                fixes += 1
            else:
                # No base station found — check if the direction makes sense for the line
                bounds = line_extents.get(lc)
                if bounds:
                    mid_lon = (bounds[0] + bounds[2]) / 2
                    mid_lat = (bounds[1] + bounds[3]) / 2
                    if prefix in ('Higashi', 'Nishi'):
                        if prefix == 'Higashi' and pt.x < mid_lon - 0.01:
                            # Named east but in western half of line
                            new_prefix = 'Nishi'
                            new_jp_prefix = '西'
                            old_jp_prefix = '東'
                        elif prefix == 'Nishi' and pt.x > mid_lon + 0.01:
                            new_prefix = 'Higashi'
                            new_jp_prefix = '東'
                            old_jp_prefix = '西'
                        else:
                            continue
                        new_name_en = new_prefix + '-' + base_name
                        new_name_jp = name_jp.replace(old_jp_prefix, new_jp_prefix, 1)
                        stations.at[idx, 'name_en'] = new_name_en
                        stations.at[idx, 'name_jp'] = new_name_jp
                        print(f"  FIX: {name_en} -> {new_name_en} (line position check)")
                        fixes += 1
                    elif prefix in ('Minami', 'Kita'):
                        if prefix == 'Minami' and pt.y > mid_lat + 0.01:
                            new_prefix = 'Kita'
                            new_jp_prefix = '北'
                            old_jp_prefix = '南'
                        elif prefix == 'Kita' and pt.y < mid_lat - 0.01:
                            new_prefix = 'Minami'
                            new_jp_prefix = '南'
                            old_jp_prefix = '北'
                        else:
                            continue
                        new_name_en = new_prefix + '-' + base_name
                        new_name_jp = name_jp.replace(old_jp_prefix, new_jp_prefix, 1)
                        stations.at[idx, 'name_en'] = new_name_en
                        stations.at[idx, 'name_jp'] = new_name_jp
                        print(f"  FIX: {name_en} -> {new_name_en} (line position check)")
                        fixes += 1

print(f"Fixed {fixes} direction names")

# ============================================================
# 3. NAME HUB STATIONS PROPERLY
# ============================================================

print("\n=== HUB STATION NAMING ===")

# Okaiken name pools for hub naming
hub_name_bases = [
    ("Koryu", "広龍"), ("Garyu", "我龍"), ("Soryu", "蒼龍"), ("Kairyu", "海龍"),
    ("Hiryu", "飛龍"), ("Asuka", "飛鳥"), ("Morinomiya", "森宮"), ("Kofukuji", "光福寺"),
    ("Inoko", "亥の子"), ("Tanren", "鍛錬"), ("Tesshin", "鉄身"), ("Gorinsan", "降臨山"),
    ("Yurumi", "緩み"), ("Tetsukage", "鉄蔭"), ("Marebito", "稀人"), ("Amatsumara", "天津麻羅"),
    ("Ninigi", "瓊瓊杵"), ("Kuninushi", "国主"), ("Amadera", "天寺"), ("Amedama", "天玉"),
    ("Shohei", "昌平"), ("Tenkyo", "天鏡"), ("Ryubi", "竜尾"), ("Mugishima", "麦島"),
    ("Nagashima", "長島"), ("Tamashima", "玉島"), ("Hozumi", "穂積"), ("Tatara", "多々良"),
    ("Kamiya", "紙屋"), ("Ichimatsu", "一松"), ("Shigetomo", "重友"), ("Shigetada", "重忠"),
    ("Ogasawara", "小笠原"), ("Kamigata", "上方"), ("Terumasa", "輝将"),
    ("Iwa", "岩"), ("Tetsu", "鉄"), ("Hikari", "光"), ("Nagisa", "渚"),
    ("Homura", "焔"), ("Kaze", "風"), ("Tsuki", "月"), ("Hana", "花"),
]

hub_suffixes = [
    ("-cho", "町"), ("-machi", "町"), ("-dori", "通"), ("-koen", "公園"),
    ("-bashi", "橋"), ("-gawa", "川"), ("-yama", "山"), ("-jima", "島"),
    ("-guchi", "口"), ("-mae", "前"), ("-minami", "南"), ("-higashi", "東"),
    ("-nishi", "西"), ("-kita", "北"), ("-naka", "中"),
]

used_names = set(stations['name_en'].unique())
hub_count = 0

for idx, row in stations.iterrows():
    name_en = str(row.get('name_en', ''))
    if 'Intersection' in name_en:
        lc = str(row.get('line_code', '')).strip()
        pt = row.geometry
        ward = get_muni(pt)

        # Find nearest original station on ANY line within 500m
        nearest_name = None
        nearest_dist = 999
        for _, st in stations.iterrows():
            st_name = str(st.get('name_en', ''))
            if 'Intersection' in st_name:
                continue
            d = st.geometry.distance(pt)
            if d < nearest_dist and d < 0.005:
                nearest_dist = d
                nearest_name = st_name

        # Generate a name
        attempts = 0
        while attempts < 100:
            attempts += 1
            base = random.choice(hub_name_bases)
            pattern = random.choice(['base_suffix', 'ward_suffix', 'near_base'])

            if pattern == 'ward_suffix' and ward and ward != 'Unknown':
                suf = random.choice(hub_suffixes[:8])
                name = ward + suf[0]
                jp = ward + suf[1]
            elif pattern == 'near_base' and nearest_name:
                suf = random.choice(hub_suffixes[:8])
                name = nearest_name + suf[0]
                jp = nearest_name + suf[1]
            else:
                suf = random.choice(hub_suffixes)
                name = base[0] + suf[0]
                jp = base[1] + suf[1]

            if name not in used_names:
                used_names.add(name)
                stations.at[idx, 'name_en'] = name
                stations.at[idx, 'name_jp'] = jp
                print(f"  {name_en} -> {name} ({jp}) — {ward}")
                hub_count += 1
                break
        else:
            # Fallback
            name = f"{ward}-{lc}hub"
            stations.at[idx, 'name_en'] = name
            used_names.add(name)
            print(f"  {name_en} -> {name} (fallback)")
            hub_count += 1

print(f"Named {hub_count} hub stations")

# ============================================================
# 4. FIX SEQUENCE NUMBERS
# ============================================================

print("\n=== FIXING SEQUENCES ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    for new_seq, (idx, row) in enumerate(line_st.iterrows(), 1):
        old_seq = row['sequence']
        if old_seq != new_seq:
            stations.at[idx, 'sequence'] = new_seq

# Fix station IDs to be sequential
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    for new_seq, (idx, row) in enumerate(line_st.iterrows(), 1):
        new_id = f"{lc}{new_seq:02d}"
        stations.at[idx, 'station_id'] = new_id

print("Sequences fixed")

# ============================================================
# 5. FINAL CHECK FOR REMAINING ISSUES
# ============================================================

print("\n=== FINAL CHECK ===")
# Check for remaining duplicates
dup_names = stations[stations.duplicated(subset=['name_en', 'line_code'], keep=False)]
if len(dup_names) > 0:
    print(f"  WARNING: {len(dup_names)} duplicate name+line entries remain")
    for _, row in dup_names.iterrows():
        print(f"    {row['station_id']} {row['name_en']} (line {row['line_code']})")

# Check for remaining "Intersection" names
hubs_remaining = stations[stations['name_en'].str.contains('Intersection', na=False)]
if len(hubs_remaining) > 0:
    print(f"  WARNING: {len(hubs_remaining)} hub stations still have generic names")
    for _, row in hubs_remaining.iterrows():
        print(f"    {row['station_id']} {row['name_en']}")

# Check for "End" names
ends = stations[stations['name_en'].str.contains('End', na=False)]
if len(ends) > 0:
    print(f"  WARNING: {len(ends)} stations still have 'End' placeholder names")

# Count by line
print(f"\nStation count by line:")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    count = len(stations[stations['line_code'].astype(str).str.strip() == lc])
    print(f"  {lc}: {count}")

print(f"\nTotal: {len(stations)} stations")
stations.to_file(stations_path, driver='GPKG')
print(f"Saved to: {stations_path}")
