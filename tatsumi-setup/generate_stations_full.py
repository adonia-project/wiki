import geopandas as gpd
import pandas as pd
import json, sys, random, math
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)  # reproducible

lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
output_path = stations_path

lines = gpd.read_file(lines_path)
existing = gpd.read_file(stations_path)
wards = gpd.read_file(wards_path)

# ============================================================
# NAME POOL — drawn from Okaiken mythology, history, geography
# ============================================================

# Mythological figures
myth_names = [
    ("Kuninushi", "国主"), ("Amadera", "天寺"), ("Susanowa", "嵐羽"), ("Amedama", "天玉"),
    ("Ninigi", "瓊瓊杵"), ("Amatsumara", "天津麻羅"), ("Marebito", "稀人"),
    ("Gorinsan", "降臨山"), ("Yurumi", "緩み"), ("Tetsukage", "鉄蔭"),
]

# Historical figures and clans
hist_names = [
    ("Shigetomo", "重友"), ("Shigetada", "重忠"), ("Terumasa", "輝将"),
    ("Ichimatsu", "一松"), ("Kamigata", "上方"), ("Ogasawara", "小笠原"),
    ("Takigawa", "滝川"), ("Shirakawa", "白川"), ("Komei", "孝明"),
]

# Geographic features (rivers, islands, mountains)
geo_names = [
    ("Kiso", "木曽"), ("Kashi", "樫"), ("Koryu", "広龍"), ("Garyu", "我龍"),
    ("Soryu", "蒼龍"), ("Kairyu", "海龍"), ("Hiryu", "飛龍"),
    ("Tenkyo", "天鏡"), ("Mugishima", "麦島"), ("Nagashima", "長島"),
    ("Tamashima", "玉島"), ("Ryubi", "竜尾"), ("Asuka", "飛鳥"),
    ("Ryushutsu", "竜出"), ("Morinomiya", "森宮"), ("Kofukuji", "光福寺"),
    ("Shohei", "昌平"), ("Toyozawa", "豊沢"), ("Settsu", "摂津"),
    ("Hozumi", "穂積"), ("Tatara", "多々良"), ("Kamiya", "紙屋"),
]

# Domain/Prefecture names (from the 48 blows)
domain_names = [
    ("Iwate", "岩手"), ("Fukushima", "福島"), ("Yamagata", "山形"),
    ("Yonezawa", "米沢"), ("Okazaki", "岡崎"), ("Aizawa", "相沢"),
    ("Ehime", "愛媛"), ("Gunma", "群馬"), ("Haruno", "春野"),
    ("Kiso", "木曽"), ("Noto", "能登"), ("Shimabara", "島原"),
    ("Shiga", "滋賀"), ("Tachibana", "橘"), ("Tochigi", "栃木"),
    ("Suzuka", "鈴鹿"), ("Seto", "瀬戸"), ("Saitama", "埼玉"),
    ("Kitabara", "北原"), ("Mito", "水戸"),
]

# Conceptual terms (from mythology)
concept_names = [
    ("Inoko", "亥の子"), ("Tanren", "鍛錬"), ("Tesshin", "鉄身"),
    ("Nenja", "念者"), ("Tsuki", "月"), ("Hana", "花"),
    ("Nagisa", "渚"), ("Homura", "焔"), ("Tsuchi", "土"),
    ("Iwa", "岩"), ("Tetsu", "鉄"), ("Kaze", "風"),
    ("Mizu", "水"), ("Hi", "日"), ("Kage", "影"),
    ("Hikari", "光"), ("Yami", "闇"), ("Koe", "声"),
]

# Common suffixes
suffixes = [
    ("-cho", "町"), ("-machi", "町"), ("-dori", "通"), ("-koen", "公園"),
    ("-guchi", "口"), ("-mae", "前"), ("-bashi", "橋"), ("-gawa", "川"),
    ("-yama", "山"), ("-jima", "島"), ("-onsen", "温泉"),
    ("-daigaku", "大学"), ("-koen", "公園"), ("-minami", "南"),
    ("-higashi", "東"), ("-nishi", "西"), ("-kita", "北"),
    ("-shimo", "下"), ("-kami", "上"), ("-naka", "中"),
]

# Directional prefixes
prefixes = [
    ("Higashi", "東"), ("Nishi", "西"), ("Minami", "南"), ("Kita", "北"),
    ("Kami", "上"), ("Shimo", "下"), ("Naka", "中"), ("Shin", "新"),
]

# ============================================================
# NAME GENERATOR
# ============================================================

all_name_pools = myth_names + hist_names + geo_names + domain_names + concept_names
used_names_en = set()
used_names_jp = set()

# Add existing station names to used set
for _, row in existing.iterrows():
    used_names_en.add(row['name_en'])
    used_names_jp.add(row['name_jp'])

def generate_name(ward_name=None, near_station=None):
    """Generate a unique station name from Okaiken lore"""
    attempts = 0
    while attempts < 200:
        attempts += 1
        base = random.choice(all_name_pools)
        base_en, base_jp = base

        # Randomly pick a pattern
        pattern = random.choice(['base_suffix', 'prefix_base', 'base_only', 'ward_suffix', 'compound'])

        if pattern == 'base_only':
            name_en = base_en
            name_jp = base_jp
        elif pattern == 'base_suffix':
            suf = random.choice(suffixes)
            name_en = base_en + suf[0]
            name_jp = base_jp + suf[1]
        elif pattern == 'prefix_base':
            pre = random.choice(prefixes)
            name_en = pre[0] + "-" + base_en
            name_jp = pre[1] + base_jp
        elif pattern == 'ward_suffix' and ward_name:
            suf = random.choice(suffixes[:8])  # common suffixes only
            name_en = ward_name + suf[0]
            name_jp = ward_name + suf[1]
        elif pattern == 'compound':
            base2 = random.choice(all_name_pools)
            if base2[0] != base_en:
                name_en = base_en + "-" + base2[0]
                name_jp = base_jp + base2[1]
            else:
                continue
        else:
            continue

        if name_en not in used_names_en and name_jp not in used_names_jp:
            used_names_en.add(name_en)
            used_names_jp.add(name_jp)
            return name_en, name_jp

    # Fallback: sequential
    idx = len(used_names_en)
    name_en = f"Station-{idx:03d}"
    name_jp = f"駅{idx:03d}"
    used_names_en.add(name_en)
    used_names_jp.add(name_jp)
    return name_en, name_jp

# ============================================================
# STATION PLACEMENT
# ============================================================

def get_ward_for_point(point):
    """Find which ward a point falls in"""
    for _, row in wards.iterrows():
        if point.within(row.geometry) or point.touches(row.geometry):
            return row['ward']
    return 'Unknown'

def haversine_km(lon1, lat1, lon2, lat2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return 2 * R * math.asin(math.sqrt(a))

# Lines that need complete station generation
lines_needing_stations = {
    'C': {'spacing_km': 1.0, 'existing': 1, 'name': 'Chuo'},
    'S': {'spacing_km': 1.1, 'existing': 4, 'name': 'Shitayanagi'},
    'I': {'spacing_km': 1.2, 'existing': 4, 'name': 'Imaichi'},
    'N': {'spacing_km': 1.1, 'existing': 0, 'name': 'Nagata'},
    'H': {'spacing_km': 1.1, 'existing': 0, 'name': 'Hitotsubashi'},
    'D': {'spacing_km': 1.1, 'existing': 0, 'name': 'Tokushige'},
    'P': {'spacing_km': 0.8, 'existing': 0, 'name': 'Port Town'},
}

# Lines that need gap-filling
lines_needing_gaps = {
    'K': {'spacing_km': 1.3, 'existing': 16, 'name': 'Tokuyama'},
}

new_stations = []
max_seq = {}
for lc in existing['line_code'].astype(str).str.strip().unique():
    max_seq[lc] = existing[existing['line_code'].astype(str).str.strip() == lc]['sequence'].max()

for _, line_row in lines.iterrows():
    lc = str(line_row['letter code']).strip()
    line_geom = line_row.geometry
    line_length_km = line_row['length_km']

    if lc not in lines_needing_stations and lc not in lines_needing_gaps:
        continue

    config = lines_needing_stations.get(lc, lines_needing_gaps.get(lc))
    spacing = config['spacing_km']

    # Get existing stations on this line
    existing_on_line = existing[existing['line_code'].astype(str).str.strip() == lc].sort_values('sequence')

    if len(existing_on_line) == 0:
        # No existing stations — generate all along the line
        n_stations = max(2, int(line_length_km / spacing))
        print(f"\n{lc} ({config['name']}): {line_length_km:.1f}km, generating {n_stations} stations at {spacing}km spacing")

        for i in range(n_stations):
            # Place station at fraction i/(n-1) along the line
            frac = i / (n_stations - 1) if n_stations > 1 else 0
            point = line_geom.interpolate(frac, normalized=True)

            # Snap to line
            nearest = nearest_points(line_geom, point)[0]

            ward = get_ward_for_point(point)
            name_en, name_jp = generate_name(ward_name=ward)

            new_stations.append({
                'station_id': f"{lc}{i+1:02d}",
                'name_en': name_en,
                'name_jp': name_jp,
                'line_code': lc,
                'sequence': i + 1,
                'ward': ward,
                'geometry': point
            })
            print(f"  {lc}{i+1:02d} {name_en} ({name_jp}) — {ward}")

    else:
        # Existing stations — fill gaps between them
        print(f"\n{lc} ({config['name']}): {line_length_km:.1f}km, {len(existing_on_line)} existing, filling gaps at {spacing}km spacing")

        # Get existing station positions along the line (as fractions)
        existing_points = []
        for _, st in existing_on_line.iterrows():
            # Find position along line
            point = st.geometry
            proj = line_geom.project(point)
            existing_points.append((proj, st))

        # Also add line endpoints
        start_proj = 0
        end_proj = line_geom.length

        all_points = [(start_proj, None)] + existing_points + [(end_proj, None)]

        # Fill gaps between consecutive points
        seq = len(existing_on_line)
        for i in range(len(all_points) - 1):
            pos1, st1 = all_points[i]
            pos2, st2 = all_points[i + 1]
            gap_km = haversine_km(
                line_geom.interpolate(pos1).x, line_geom.interpolate(pos1).y,
                line_geom.interpolate(pos2).x, line_geom.interpolate(pos2).y
            )

            if gap_km > spacing * 1.8:
                # Need to insert stations
                n_insert = int(gap_km / spacing) - 1
                for j in range(n_insert):
                    frac = (j + 1) / (n_insert + 1)
                    pos = pos1 + (pos2 - pos1) * frac
                    point = line_geom.interpolate(pos)

                    ward = get_ward_for_point(point)
                    name_en, name_jp = generate_name(ward_name=ward)

                    seq += 1
                    new_stations.append({
                        'station_id': f"{lc}{seq:02d}",
                        'name_en': name_en,
                        'name_jp': name_jp,
                        'line_code': lc,
                        'sequence': seq,
                        'ward': ward,
                        'geometry': point
                    })
                    print(f"  {lc}{seq:02d} {name_en} ({name_jp}) — {ward} (gap fill)")

# ============================================================
# HUB DETECTION
# ============================================================

print("\n=== HUB DETECTION ===")
# Combine all stations (existing + new)
all_stations = list(existing.itertuples(index=False)) + new_stations
hub_threshold = 0.003  # ~300m in degrees

hubs = {}
for i, s1 in enumerate(all_stations):
    for j, s2 in enumerate(all_stations):
        if i >= j:
            continue
        lc1 = str(getattr(s1, 'line_code', '')).strip()
        lc2 = str(getattr(s2, 'line_code', '')).strip()
        if lc1 == lc2:
            continue

        g1 = s1.geometry if hasattr(s1, 'geometry') else s1['geometry']
        g2 = s2.geometry if hasattr(s2, 'geometry') else s2['geometry']

        dist = g1.distance(g2)
        if dist < hub_threshold:
            name1 = s1.name_en if hasattr(s1, 'name_en') else s1['name_en']
            name2 = s2.name_en if hasattr(s2, 'name_en') else s2['name_en']
            key = tuple(sorted([name1, name2]))
            if key not in hubs:
                hubs[key] = (name1, name2, lc1, lc2, dist)
                print(f"  HUB: {name1} ({lc1}) <-> {name2} ({lc2}) — {dist*111000:.0f}m")

# ============================================================
# AIRPORT STATIONS
# ============================================================

print("\n=== AIRPORT STATIONS ===")
# Okami-Tobu International Airport on Ikoshima (reclaimed island, ~4km east of Tobu waterfront)
# Served by: OR Line (Terminal 1), Imaichi Line (Terminal 2), Santetsu (private)
# For metro: Imaichi Line (I) station at Terminal 2
# Also add OR Line station at Terminal 1 (often included in transit data)
airport_loc_t1 = Point(158.265385, -16.667177)  # Terminal 1
airport_loc_t2 = Point(158.260942, -16.662468)  # Terminal 2

# Imaichi Line airport station (Terminal 2)
i_max = max([s['sequence'] for s in new_stations if s['line_code'] == 'I'], default=4)
new_stations.append({
    'station_id': f"I{i_max+1:02d}",
    'name_en': 'Okami-Tobu Airport (Terminal 2)',
    'name_jp': '岡見東部空港（第2ターミナル）',
    'line_code': 'I',
    'sequence': i_max + 1,
    'ward': get_ward_for_point(airport_loc_t2),
    'geometry': airport_loc_t2
})
print(f"  I{i_max+1:02d} Okami-Tobu Airport (Terminal 2) — {get_ward_for_point(airport_loc_t2)}")

# OR Line station at Terminal 1 (include as it's part of the airport transit hub)
# Use line code 'R' for OR Line (Okaiken Railways)
new_stations.append({
    'station_id': 'R01',
    'name_en': 'Okami-Tobu Airport (Terminal 1)',
    'name_jp': '岡見東部空港（第1ターミナル）',
    'line_code': 'R',
    'sequence': 1,
    'ward': get_ward_for_point(airport_loc_t1),
    'geometry': airport_loc_t1
})
print(f"  R01 Okami-Tobu Airport (Terminal 1) — {get_ward_for_point(airport_loc_t1)}")

# ============================================================
# SAVE
# ============================================================

print(f"\n=== SUMMARY ===")
print(f"Existing stations: {len(existing)}")
print(f"New stations: {len(new_stations)}")
print(f"Total: {len(existing) + len(new_stations)}")
print(f"Hubs detected: {len(hubs)}")

# Combine and save
if new_stations:
    new_gdf = gpd.GeoDataFrame(new_stations, crs='EPSG:4326')
    combined = pd.concat([existing, new_gdf], ignore_index=True)
    combined.to_file(output_path, driver='GPKG')
    print(f"\nSaved {len(combined)} stations to: {output_path}")
else:
    print("No new stations to add")
