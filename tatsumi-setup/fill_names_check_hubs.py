import geopandas as gpd
import sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
wiki_base = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data'

or_stations = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')
muns = gpd.read_file(f'{wiki_base}\\municipality_borders\\OK-01.gpkg')

ISLAND_NAMES = {'Chichijima', 'Hahajima', 'Ioto', 'Nishinoshima', 'Minamitorishima',
                'Mukojima', 'Ototojima', 'Anijima', 'Meijima', 'Imotojima',
                'Minamijima', 'Okinotorishima'}
muns_mainland = muns[~muns['Name'].isin(ISLAND_NAMES)].copy()

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# ============================================================
# STEP 1: FIND ALL STATIONS WITH BLANK/EMPTY NAMES
# ============================================================

print("=" * 80)
print("STEP 1: FINDING BLANK/EMPTY STATION NAMES")
print("=" * 80)

all_stations = []
for _, row in or_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'OR',
        'geometry': row.geometry,
        'source': 'OR'
    })
for _, row in metro_stations.iterrows():
    name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
    all_stations.append({
        'name': name,
        'line': str(row.get('line_id', '')).strip(),
        'system': 'Metro',
        'geometry': row.geometry,
        'source': 'Metro'
    })
for _, row in private_stations.iterrows():
    all_stations.append({
        'name': str(row.get('name_en', '')).strip(),
        'line': str(row.get('line_name', '')).strip(),
        'system': 'Private',
        'geometry': row.geometry,
        'source': 'Private'
    })

blanks = [s for s in all_stations if not s['name'] or s['name'] == '' or s['name'] == 'None' or s['name'] == 'nan']
print(f"\n  Total stations: {len(all_stations)}")
print(f"  Blank/empty names: {len(blanks)}")

if blanks:
    print(f"\n  BLANK STATIONS:")
    for s in blanks:
        d = dist_km(s['geometry'], okami_chuo) if okami_chuo else 0
        print(f"    {s['system']:>7s}  {s['line']:45s}  ({s['geometry'].x:.4f}, {s['geometry'].y:.4f})  {d:.1f}km from Chuo")

# ============================================================
# STEP 2: GET MUNICIPALITY/WARD NAMES FOR GEOGRAPHIC CONTEXT
# ============================================================

# Load wards
wards = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI_WARDS.gpkg')

ward_list = []
for _, w in wards.iterrows():
    ward_list.append({
        'name': str(w.get('ward', '')).strip(),
        'geom': w.geometry
    })

mun_list = []
for _, m in muns_mainland.iterrows():
    mun_list.append({
        'name': str(m.get('Name', '')).strip(),
        'density': float(m.get('density', 0) or 0),
        'geom': m.geometry
    })

def get_area_name(pt):
    for w in ward_list:
        if w['geom'].contains(pt):
            return w['name'], 'ward'
    for m in mun_list:
        if m['geom'].contains(pt):
            return m['name'], 'municipality'
    # Nearest
    best = None
    best_d = 999
    for m in mun_list:
        d = m['geom'].distance(pt)
        if d < best_d:
            best_d = d
            best = m
    if best:
        return best['name'], 'municipality'
    return 'Unknown', 'none'

# ============================================================
# STEP 3: NAME THE BLANK STATIONS
# Use geographic context: municipality name, nearby landmarks,
# distance from center, nearby station names
# ============================================================

# Real Japanese place name pool (for creative naming)
NAME_POOL = """Abiko,Aburatsubo,Ageo,Akishima,Amagi,Amami,Anamizu,Anjo,Aomori,Arao,Asago,Asahi,Asahikawa,Asakayama,Asuke,Atami,Atsugi,Ayabe,Ayakawa,Bingo,Chidori,Chigasaki,Chita,Chofu,Choshi,Chuo,Daito,Echigo,Echizen,Ena,Enzan,Fujieda,Fujiidera,Fujikawaguchiko,Fujimi,Fujinomiya,Fujioka,Fujisawa,Fukaya,Fukuchi,Fukuchiyama,Fukui,Fukumitsu,Fukuroi,Funabashi,Furano,Furubira,Fusa,Gojo,Gotsu,Gubochi,Gujo,Haibara,Hakata,Hakone,Hakusan,Hamada,Hamamatsu,Hanamaki,Handa,Haneda,Hara,Hashimoto,Hasuda,Hatsukaichi,Hekinan,Hibiki,Hida,Higashi,Hioki,Hirakata,Hirara,Hirogawa,Hisai,Hitachi,Hitachinaka,Hitoyoshi,Hofu,Hokota,Honjo,Horyuji,Ibusuki,Ichihara,Ichikawa,Ichinomiya,Iida,Iizuka,Imabari,Imari,Ina,Inabe,Inawashiro,Inuyama,Ioujima,Ise,Isehara,Ishibashi,Ishikawa,Ishinomaki,Ito,Itoigawa,Iwade,Iwai,Iwakura,Iwakuni,Iwamura,Izumi,Izumisano,Izumozaki,Izumo,Joetsu,Joyo,Kada,Kaizuka,Kakamigahara,Kakegawa,Kamakura,Kamigori,Kamo,Kanaya,Kanda,Kanegasaki,Kani,Kanonji,Kanra,Kasai,Kasama,Kashiba,Kashiwa,Kasugai,Kasumi,Katori,Katsuyama,Kawachinagano,Kawagoe,Kawaguchi,Kawai,Kawanishi,Kawasaki,Kazo,Keihoku,Kibichuo,Kimitsu,Kitakami,Kitsuki,Kiyama,Kiyosu,Kizu,Kobe,Kochi,Koga,Koguchi,Kosai,Koshi,Koshigaya,Kozakai,Kozuki,Kumagaya,Kumano,Kumatori,Kurashiki,Kurihara,Kurobe,Kuroishi,Kuwana,Kuzumaki,Maebashi,Maizuru,Makurazaki,Matsubara,Matsue,Matsuida,Matsuyama,Minakuchi,Minano,Minobu,Minoh,Mino,Mira,Misaki,Misawa,Mishima,Mito,Miura,Miyagawa,Miyakonojo,Miyama,Miyashiro,Miyata,Miyazu,Mizunami,Moka,Mombetsu,Moriya,Muko,Murakami,Muro,Mutsu,Nabari,Nagahama,Nagai,Nagaoka,Nagara,Nagasaki,Nagawa,Naha,Naka,Nakamura,Nakanojo,Namerikawa,Nanao,Narashi,Narita,Nasu,Natori,Naze,Nemuro,Niigata,Niihama,Nikko,Ninohe,Nirasaki,Nishio,Nishiwaki,Nitta,Nobeoka,Noboribetsu,Noda,Nogata,Nohechi,Noshiro,Obama,Obi,Obihiro,Odate,Ogaki,Ogawa,Oguchi,Oguni,Okaya,Okayama,Okazaki,Okegawa,Okutama,Omuta,Onan,Onoda,Otaki,Otaru,Otsu,Owase,Oya,Oyama,Oyodo,Rifu,Rumoi,Sabae,Sadamatsu,Sagara,Saijo,Saitama,Sakai,Sakata,Sakurai,Sano,Sasebo,Satsuma,Sendai,Shibetsu,Shibukawa,Shibushi,Shichinohe,Shimoda,Shimonoseki,Shingu,Shinjo,Shinonsen,Shintoku,Shirakawa,Shiso,Shizuoka,Shobara,Shunan,Sodegaura,Soka,Soma,Sumoto,Susaki,Suzaka,Suzen,Tabata,Tabuse,Tado,Taisha,Tajima,Takagi,Takahagi,Takahama,Takahashi,Takaoka,Takarazuka,Takasago,Takatsuki,Takayama,Takeno,Takerubo,Takefu,Tamano,Tamba,Tanabe,Tanashi,Tanba,Tendo,Toba,Toki,Tokoname,Tokorozawa,Tomakomai,Tome,Tomi,Tomigusuku,Tomonoura,Tottori,Toyama,Toyohashi,Toyokawa,Toyoma,Toyono,Toyosaka,Toyota,Toyo,Tsu,Tsubame,Tsubata,Tsuchiura,Tsuga,Tsuruga,Tsuruoka,Tsuyama,Ube,Uchihara,Ueda,Uji,Ujiyamada,Uma,Uozu,Urahama,Ureshino,Ushiku,Uwajima,Wajima,Wakasa,Wakayama,Wakkanai,Yabu,Yachiyo,Yaita,Yamagata,Yamakita,Yamamoto,Yamanashi,Yamanouchi,Yamasaki,Yamato,Yamatokoriyama,Yamatsuri,Yanaizu,Yao,Yasawa,Yokkaichi,Yokohama,Yokotachi,Yokote,Yomitan,Yonabaru,Yonago,Yoshida,Yoshikawa,Yoshino,Yoshitomi,Yugawara,Yukuhashi,Zentsuji"""

names = [n.strip() for n in NAME_POOL.split(',') if n.strip()]
used_names = set(s['name'] for s in all_stations if s['name'] and s['name'] != 'None')
available_pool = [n for n in names if n not in used_names]

import random
random.seed(42)

# Directional helper
def get_direction(pt, ref_pt):
    """Get directional suffix based on position relative to ref."""
    dx = pt.x - ref_pt.x
    dy = pt.y - ref_pt.y
    if abs(dx) > abs(dy):
        if dx > 0:
            return 'Higashi'  # East
        else:
            return 'Nishi'  # West
    else:
        if dy > 0:
            return 'Minami'  # South (in southern hemisphere, positive y is south)
        else:
            return 'Kita'  # North

# Name the blank stations
print(f"\n" + "=" * 80)
print("STEP 3: NAMING BLANK STATIONS")
print("=" * 80)

named_count = 0
for s in blanks:
    pt = s['geometry']
    area_name, area_type = get_area_name(pt)
    d = dist_km(pt, okami_chuo) if okami_chuo else 0
    direction = get_direction(pt, okami_chuo) if okami_chuo else ''

    # Strategy:
    # 1. If in a ward/municipality, use a creative name from the pool
    #    (avoid using the ward/municipality name directly since we already did that)
    # 2. If near a geographic feature, reference it
    # 3. If nothing else, use a directional name
    
    # Pick a name from the pool
    new_name = None
    for _ in range(200):
        candidate = random.choice(available_pool)
        if candidate not in used_names:
            new_name = candidate
            used_names.add(candidate)
            available_pool.remove(candidate)
            break
    
    if not new_name:
        # Fallback: use area name + direction
        new_name = f"{direction}-{area_name}" if area_name != 'Unknown' else f"Station-{named_count+1}"
    
    print(f"  {s['system']:>7s}  {s['line']:45s}  -> {new_name:<20s}  ({area_name}, {d:.1f}km from Chuo, {direction})")
    s['name'] = new_name
    named_count += 1

print(f"\n  Named {named_count} blank stations")

# ============================================================
# STEP 4: SAVE UPDATED NAMES BACK TO SOURCE FILES
# ============================================================

print(f"\n" + "=" * 80)
print("STEP 4: SAVING UPDATED NAMES")
print("=" * 80)

# Update OR stations
or_changed = 0
for s in all_stations:
    if s['source'] != 'OR' or not s['name']:
        continue
    if s['name'] in [str(r.get('name_en','')).strip() for _, r in or_stations.iterrows() if str(r.get('name_en','')).strip()]:
        continue  # already has a name
    for idx, row in or_stations.iterrows():
        if row.geometry is None:
            continue
        old_name = str(row.get('name_en', '')).strip()
        if (not old_name or old_name == 'None') and row.geometry.equals(s['geometry']):
            or_stations.at[idx, 'name_en'] = s['name']
            or_changed += 1
            break

# Update Metro stations
metro_changed = 0
for s in all_stations:
    if s['source'] != 'Metro' or not s['name']:
        continue
    for idx, row in metro_stations.iterrows():
        if row.geometry is None:
            continue
        old_name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
        if (not old_name or old_name == 'None') and row.geometry.equals(s['geometry']):
            metro_stations.at[idx, 'name_en'] = s['name']
            metro_changed += 1
            break

# Update Private stations
private_changed = 0
for s in all_stations:
    if s['source'] != 'Private' or not s['name']:
        continue
    for idx, row in private_stations.iterrows():
        if row.geometry is None:
            continue
        old_name = str(row.get('name_en', '')).strip()
        if (not old_name or old_name == 'None') and row.geometry.equals(s['geometry']):
            private_stations.at[idx, 'name_en'] = s['name']
            private_changed += 1
            break

print(f"  OR stations updated: {or_changed}")
print(f"  Metro stations updated: {metro_changed}")
print(f"  Private stations updated: {private_changed}")

# Save
or_stations.to_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations', driver='GPKG')
metro_stations.to_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
private_stations.to_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations', driver='GPKG')
print(f"  All saved")

# ============================================================
# STEP 5: CHECK FOR NEW HUBS
# ============================================================

print(f"\n" + "=" * 80)
print("STEP 5: HUB DETECTION (ALL STATIONS IN OK-1)")
print("=" * 80)

# Filter to OK-1 only
pref_geom = muns_mainland.geometry.unary_union

def is_in_pref(pt):
    return pref_geom.buffer(0.05).contains(pt) or pref_geom.distance(pt) < 0.05

ok1_stations = [s for s in all_stations if is_in_pref(s['geometry'])]
print(f"  Stations in OK-1: {len(ok1_stations)}")

# Hub detection
THRESHOLD = 0.5
visited = set()
hubs = []
for i, s1 in enumerate(ok1_stations):
    if i in visited:
        continue
    cluster = [s1]
    visited.add(i)
    for j, s2 in enumerate(ok1_stations):
        if j in visited:
            continue
        if dist_km(s1['geometry'], s2['geometry']) < THRESHOLD:
            cluster.append(s2)
            visited.add(j)
    
    lines = set(s['line'] for s in cluster)
    systems = set(s['system'] for s in cluster)
    names = set(s['name'] for s in cluster)
    
    if len(lines) >= 2:
        d = dist_km(s1['geometry'], okami_chuo) if okami_chuo else 0
        hubs.append({
            'lines': lines,
            'systems': systems,
            'names': names,
            'n_lines': len(lines),
            'n_systems': len(systems),
            'n_stations': len(cluster),
            'd_center': d,
            'cluster': cluster
        })

hubs.sort(key=lambda x: (-x['n_lines'], x['d_center']))

print(f"\n  Hubs found: {len(hubs)} (2+ lines)")
print(f"\n  {'Hub':<30s} {'Lines':>5s} {'Sys':>5s} {'Dist':>5s}  {'Lines converging'}")
print(f"  {'-'*30} {'-'*5} {'-'*5} {'-'*5}  {'-'*60}")

for hub in hubs[:50]:
    # Get best name
    name = ''
    # Prefer OR or Metro name
    for s in hub['cluster']:
        if s['system'] in ('OR', 'Metro'):
            name = s['name']
            break
    if not name:
        name = list(hub['names'])[0]
    
    lines_str = ', '.join(sorted(hub['lines']))
    sys_str = '+'.join(sorted(hub['systems']))
    print(f"  {name:<30s} {hub['n_lines']:>5d} {sys_str:>5s} {hub['d_center']:>5.1f}km  {lines_str}")

# Show new hubs (3+ lines) that weren't in the previous analysis
print(f"\n  NEW HUBS (3+ lines, may be new from extended lines):")
prev_hubs = {'Okami Chuo', 'Kachidoki', 'Otemachi', 'Iroha', 'Aoyama Yagura', 
             'Nagashima-Honcho', 'Yamabe', 'Yui-tani', 'Minami Okami',
             'Asahimachi Chuo', 'Tamashima Kitaguchi', 'Beni', 'Hozumi-Oiwake',
             'Taisho', 'Kamiya-cho', 'Tochigi', 'Isaniwa', 'Tobeguchi',
             'Hiyori-cho', 'Aoi', 'Itobashi', 'Kasuganohara', 'Hon-Kitahama',
             'Nanboku Nagashima', 'Hino', 'Tomita', 'Suminoe', 'Yugawara',
             'Tamade', 'Bandaimachi', 'Takagawa', 'Tokushige', 'Rokumanji',
             'Yama', 'Nagatacho', 'Minato', 'Amatsumara-machi', 'Eikou-cho',
             'Tsukimiyama'}

for hub in hubs:
    if hub['n_lines'] >= 3:
        name = ''
        for s in hub['cluster']:
            if s['system'] in ('OR', 'Metro'):
                name = s['name']
                break
        if not name:
            name = list(hub['names'])[0]
        if name not in prev_hubs:
            print(f"    *** NEW: {name:<30s} {hub['n_lines']} lines ({', '.join(sorted(hub['lines']))})")
