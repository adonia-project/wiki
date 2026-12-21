import geopandas as gpd
import pandas as pd
import json, sys, random, math
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path)
muni = gpd.read_file(muni_gpkg)

# Build municipality lookup for ward assignment
muni_geoms = [(row['Name'], row.geometry) for _, row in muni.iterrows()]

def get_ward_for_point(point):
    for mname, mgeom in muni_geoms:
        if point.within(mgeom) or point.touches(mgeom):
            return mname
    return 'Unknown'

# Keep only original stations (lines M, T, A, B, Z keep all)
# Lines C, S, I, K keep only original count
# Lines N, H, D, P, R remove all (will regenerate)
original_counts = {'M': 42, 'Z': 60, 'T': 34, 'A': 20, 'B': 24, 'C': 1, 'S': 4, 'I': 4, 'K': 16}
keep_lines = set(original_counts.keys())

kept = []
removed = 0
for _, row in stations.iterrows():
    lc = str(row['line_code']).strip()
    if lc in keep_lines:
        # Keep original stations — sort by sequence and keep first N
        # We'll filter by sequence number
        seq = row['sequence']
        if lc in original_counts and seq <= original_counts[lc]:
            kept.append(row)
        elif lc not in original_counts:
            kept.append(row)
        else:
            removed += 1
    elif lc in ('R',):
        kept.append(row)  # keep airport stations
    else:
        removed += 1

print(f"Keeping {len(kept)} original stations, removing {removed} generated")

# Convert to GeoDataFrame
existing = gpd.GeoDataFrame(kept, crs='EPSG:4326')

# ============================================================
# NAME POOL
# ============================================================

myth_names = [
    ("Kuninushi", "国主"), ("Amadera", "天寺"), ("Susanowa", "嵐羽"), ("Amedama", "天玉"),
    ("Ninigi", "瓊瓊杵"), ("Amatsumara", "天津麻羅"), ("Marebito", "稀人"),
    ("Gorinsan", "降臨山"), ("Yurumi", "緩み"), ("Tetsukage", "鉄蔭"),
]
hist_names = [
    ("Shigetomo", "重友"), ("Shigetada", "重忠"), ("Terumasa", "輝将"),
    ("Ichimatsu", "一松"), ("Kamigata", "上方"), ("Ogasawara", "小笠原"),
    ("Takigawa", "滝川"), ("Shirakawa", "白川"), ("Komei", "孝明"),
]
geo_names = [
    ("Kiso", "木曽"), ("Kashi", "樫"), ("Koryu", "広龍"), ("Garyu", "我龍"),
    ("Soryu", "蒼龍"), ("Kairyu", "海龍"), ("Hiryu", "飛龍"),
    ("Tenkyo", "天鏡"), ("Mugishima", "麦島"), ("Nagashima", "長島"),
    ("Tamashima", "玉島"), ("Ryubi", "竜尾"), ("Asuka", "飛鳥"),
    ("Ryushutsu", "竜出"), ("Morinomiya", "森宮"), ("Kofukuji", "光福寺"),
    ("Shohei", "昌平"), ("Toyozawa", "豊沢"), ("Settsu", "摂津"),
    ("Hozumi", "穂積"), ("Tatara", "多々良"), ("Kamiya", "紙屋"),
]
domain_names = [
    ("Iwate", "岩手"), ("Fukushima", "福島"), ("Yamagata", "山形"),
    ("Yonezawa", "米沢"), ("Okazaki", "岡崎"), ("Aizawa", "相沢"),
    ("Ehime", "愛媛"), ("Gunma", "群馬"), ("Haruno", "春野"),
    ("Kiso", "木曽"), ("Noto", "能登"), ("Shimabara", "島原"),
    ("Shiga", "滋賀"), ("Tachibana", "橘"), ("Tochigi", "栃木"),
    ("Suzuka", "鈴鹿"), ("Seto", "瀬戸"), ("Saitama", "埼玉"),
    ("Kitabara", "北原"), ("Mito", "水戸"),
]
concept_names = [
    ("Inoko", "亥の子"), ("Tanren", "鍛錬"), ("Tesshin", "鉄身"),
    ("Nenja", "念者"), ("Tsuki", "月"), ("Hana", "花"),
    ("Nagisa", "渚"), ("Homura", "焔"), ("Tsuchi", "土"),
    ("Iwa", "岩"), ("Tetsu", "鉄"), ("Kaze", "風"),
    ("Mizu", "水"), ("Hi", "日"), ("Kage", "影"),
    ("Hikari", "光"), ("Yami", "闇"), ("Koe", "声"),
]
suffixes = [
    ("-cho", "町"), ("-machi", "町"), ("-dori", "通"), ("-koen", "公園"),
    ("-guchi", "口"), ("-mae", "前"), ("-bashi", "橋"), ("-gawa", "川"),
    ("-yama", "山"), ("-jima", "島"), ("-onsen", "温泉"),
    ("-daigaku", "大学"), ("-minami", "南"), ("-higashi", "東"),
    ("-nishi", "西"), ("-kita", "北"), ("-shimo", "下"), ("-kami", "上"),
    ("-naka", "中"),
]
prefixes = [
    ("Higashi", "東"), ("Nishi", "西"), ("Minami", "南"), ("Kita", "北"),
    ("Kami", "上"), ("Shimo", "下"), ("Naka", "中"), ("Shin", "新"),
]

all_name_pools = myth_names + hist_names + geo_names + domain_names + concept_names
used_names_en = set(row['name_en'] for _, row in existing.iterrows())
used_names_jp = set(row['name_jp'] for _, row in existing.iterrows())

def generate_name(ward_name=None):
    attempts = 0
    while attempts < 200:
        attempts += 1
        base = random.choice(all_name_pools)
        base_en, base_jp = base
        pattern = random.choice(['base_suffix', 'prefix_base', 'base_only', 'compound'])
        if pattern == 'base_only':
            name_en, name_jp = base_en, base_jp
        elif pattern == 'base_suffix':
            suf = random.choice(suffixes)
            name_en = base_en + suf[0]
            name_jp = base_jp + suf[1]
        elif pattern == 'prefix_base':
            pre = random.choice(prefixes)
            name_en = pre[0] + "-" + base_en
            name_jp = pre[1] + base_jp
        elif pattern == 'compound':
            base2 = random.choice(all_name_pools)
            if base2[0] != base_en:
                name_en = base_en + "-" + base2[0]
                name_jp = base_jp + base2[1]
            else:
                continue
        if name_en not in used_names_en and name_jp not in used_names_jp:
            used_names_en.add(name_en)
            used_names_jp.add(name_jp)
            return name_en, name_jp
    idx = len(used_names_en)
    name_en = f"Station-{idx:03d}"
    name_jp = f"駅{idx:03d}"
    used_names_en.add(name_en)
    used_names_jp.add(name_jp)
    return name_en, name_jp

def haversine_km(lon1, lat1, lon2, lat2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return 2 * R * math.asin(math.sqrt(a))

# ============================================================
# WIDER SPACING for 6-10 car trains
# Urban core: 1.5-2.0 km
# Suburban: 2.5-3.5 km
# ============================================================

# All lines need regeneration
# Spacing varies: tighter in urban core, wider in suburbs
# Use a graduated spacing approach

lines_config = {
    'C': {'spacing_urban': 1.8, 'spacing_suburban': 2.5, 'name': 'Chuo'},
    'S': {'spacing_urban': 1.8, 'spacing_suburban': 3.0, 'name': 'Shitayanagi'},
    'I': {'spacing_urban': 1.5, 'spacing_suburban': 2.0, 'name': 'Imaichi'},
    'N': {'spacing_urban': 1.8, 'spacing_suburban': 3.0, 'name': 'Nagata'},
    'H': {'spacing_urban': 1.8, 'spacing_suburban': 3.0, 'name': 'Hitotsubashi'},
    'D': {'spacing_urban': 1.8, 'spacing_suburban': 3.0, 'name': 'Tokushige'},
    'P': {'spacing_urban': 1.2, 'spacing_suburban': 1.5, 'name': 'Port Town'},  # AGT, shorter trains
    'K': {'spacing_urban': 1.8, 'spacing_suburban': 2.5, 'name': 'Tokuyama'},
}

# Okami city boundary for urban/suburban determination
okami_geom = muni[muni['Name'] == 'Okami'].geometry.iloc[0]

new_stations = []

for _, line_row in lines.iterrows():
    lc = str(line_row['letter code']).strip()
    if lc not in lines_config:
        continue

    config = lines_config[lc]
    line_geom = line_row.geometry
    line_length_km = line_row['length_km']

    existing_on_line = existing[existing['line_code'].astype(str).str.strip() == lc].sort_values('sequence')

    if len(existing_on_line) == 0:
        # Generate all stations with graduated spacing
        # Sample points along the line, check if urban or suburban
        n_urban = 0
        n_suburban = 0
        # Walk along the line, placing stations at variable spacing
        total_length = line_geom.length  # in degrees
        total_km = line_length_km

        # Estimate number of stations
        # Count how much of the line is urban vs suburban
        samples = 100
        urban_fraction = 0
        for s in range(samples):
            frac = s / samples
            pt = line_geom.interpolate(frac, normalized=True)
            if okami_geom.contains(pt) or okami_geom.touches(pt):
                urban_fraction += 1
        urban_fraction /= samples

        urban_km = total_km * urban_fraction
        suburban_km = total_km * (1 - urban_fraction)
        n_urban_st = max(1, int(urban_km / config['spacing_urban']))
        n_suburban_st = max(1, int(suburban_km / config['spacing_suburban']))
        n_total = n_urban_st + n_suburban_st

        print(f"\n{lc} ({config['name']}): {total_km:.1f}km ({urban_km:.1f} urban + {suburban_km:.1f} suburban), ~{n_total} stations")

        # Walk along the line placing stations
        pos = 0  # fraction along line
        seq = 0
        spacing_urban_frac = config['spacing_urban'] / total_km
        spacing_suburban_frac = config['spacing_suburban'] / total_km

        while pos < 1.0 - 0.001:
            pt = line_geom.interpolate(pos, normalized=True)
            is_urban = okami_geom.contains(pt) or okami_geom.touches(pt)
            spacing_frac = spacing_urban_frac if is_urban else spacing_suburban_frac

            seq += 1
            ward = get_ward_for_point(pt)
            name_en, name_jp = generate_name(ward_name=ward)
            new_stations.append({
                'station_id': f"{lc}{seq:02d}",
                'name_en': name_en,
                'name_jp': name_jp,
                'line_code': lc,
                'sequence': seq,
                'ward': ward,
                'geometry': pt
            })
            print(f"  {lc}{seq:02d} {name_en} ({name_jp}) — {ward}")

            pos += spacing_frac

    else:
        # Fill gaps between existing stations
        print(f"\n{lc} ({config['name']}): {line_length_km:.1f}km, {len(existing_on_line)} existing, filling gaps")

        existing_points = []
        for _, st in existing_on_line.iterrows():
            proj = line_geom.project(st.geometry)
            existing_points.append((proj, st))

        all_points = [(0, None)] + existing_points + [(line_geom.length, None)]

        seq = len(existing_on_line)
        for i in range(len(all_points) - 1):
            pos1, st1 = all_points[i]
            pos2, st2 = all_points[i + 1]
            gap_km = haversine_km(
                line_geom.interpolate(pos1).x, line_geom.interpolate(pos1).y,
                line_geom.interpolate(pos2).x, line_geom.interpolate(pos2).y
            )

            # Determine if this gap is urban or suburban
            mid_pos = (pos1 + pos2) / 2
            mid_pt = line_geom.interpolate(mid_pos)
            is_urban = okami_geom.contains(mid_pt) or okami_geom.touches(mid_pt)
            spacing = config['spacing_urban'] if is_urban else config['spacing_suburban']

            if gap_km > spacing * 1.8:
                n_insert = int(gap_km / spacing) - 1
                for j in range(n_insert):
                    frac = (j + 1) / (n_insert + 1)
                    pos = pos1 + (pos2 - pos1) * frac
                    pt = line_geom.interpolate(pos)
                    ward = get_ward_for_point(pt)
                    name_en, name_jp = generate_name(ward_name=ward)
                    seq += 1
                    new_stations.append({
                        'station_id': f"{lc}{seq:02d}",
                        'name_en': name_en,
                        'name_jp': name_jp,
                        'line_code': lc,
                        'sequence': seq,
                        'ward': ward,
                        'geometry': pt
                    })
                    print(f"  {lc}{seq:02d} {name_en} ({name_jp}) — {ward} (gap)")

# ============================================================
# AIRPORT STATIONS
# ============================================================
print("\n=== AIRPORT STATIONS ===")
airport_t1 = Point(158.265385, -16.667177)
airport_t2 = Point(158.260942, -16.662468)

i_max = max([s['sequence'] for s in new_stations if s['line_code'] == 'I'], default=4)
new_stations.append({
    'station_id': f"I{i_max+1:02d}",
    'name_en': 'Okami-Tobu Airport (Terminal 2)',
    'name_jp': '岡見東部空港（第2ターミナル）',
    'line_code': 'I',
    'sequence': i_max + 1,
    'ward': get_ward_for_point(airport_t2),
    'geometry': airport_t2
})
print(f"  I{i_max+1:02d} Okami-Tobu Airport (Terminal 2)")

new_stations.append({
    'station_id': 'R01',
    'name_en': 'Okami-Tobu Airport (Terminal 1)',
    'name_jp': '岡見東部空港（第1ターミナル）',
    'line_code': 'R',
    'sequence': 1,
    'ward': get_ward_for_point(airport_t1),
    'geometry': airport_t1
})
print(f"  R01 Okami-Tobu Airport (Terminal 1)")

# ============================================================
# SAVE
# ============================================================
print(f"\n=== SUMMARY ===")
print(f"Kept original: {len(existing)}")
print(f"New stations: {len(new_stations)}")
print(f"Total: {len(existing) + len(new_stations)}")

if new_stations:
    new_gdf = gpd.GeoDataFrame(new_stations, crs='EPSG:4326')
    combined = pd.concat([existing, new_gdf], ignore_index=True)
    combined.to_file(stations_path, driver='GPKG')
    print(f"Saved {len(combined)} stations to: {stations_path}")
