import geopandas as gpd
import pandas as pd
import sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_stations = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Find all stations with scattered base names (spread > 20km)
# Focus on the worst offenders: Tobe (9 variants, 14.5km), Nishio (112km), 
# Shimonoseki (105km), Asakayama (121km), Akira (168km), etc.

# Build all station list
all_stations = []
for _, row in or_stations.iterrows():
    all_stations.append({'name': str(row.get('name_en', '')).strip(), 'line': str(row.get('line_name', '')).strip(), 'system': 'OR', 'geometry': row.geometry, 'source': 'OR', 'idx': row.name})
for _, row in metro_stations.iterrows():
    name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
    all_stations.append({'name': name, 'line': str(row.get('line_code', '')).strip(), 'system': 'Metro', 'geometry': row.geometry, 'source': 'Metro', 'idx': row.name})
for _, row in private_stations.iterrows():
    all_stations.append({'name': str(row.get('name_en', '')).strip(), 'line': str(row.get('line_name', '')).strip(), 'system': 'Private', 'geometry': row.geometry, 'source': 'Private', 'idx': row.name})

# Parse base names (strip common suffixes)
SUFFIXES = ['-shi', '-cho', '-machi', '-hara', '-no', '-sawa', '-gawa', '-yama', '-higashi', '-kita', '-minami', '-nishi', '-ko']

def get_base(name):
    for suf in SUFFIXES:
        if name.endswith(suf):
            return name[:-len(suf)], suf
    if name.startswith('Hon-'):
        return name[4:], '-hon'
    return name, ''

# Group by base name
base_groups = defaultdict(list)
for s in all_stations:
    base, suffix = get_base(s['name'])
    if base and len(base) >= 3:
        base_groups[base].append(s)

# Find scattered groups (spread > 20km)
print("=== SCATTERED NAME GROUPS TO FIX ===\n")

# Pool of replacement names
NAME_POOL = """Abiko,Aburatsubo,Ageo,Akishima,Amagi,Amami,Anamizu,Anjo,Aomori,Arao,Asago,Asahi,Asahikawa,Asakayama,Asuke,Atami,Atsugi,Ayabe,Ayakawa,Bingo,Chidori,Chigasaki,Chita,Chofu,Choshi,Chuo,Daito,Echigo,Echizen,Ena,Enzan,Fujieda,Fujiidera,Fujikawaguchiko,Fujimi,Fujinomiya,Fujioka,Fujisawa,Fukaya,Fukuchi,Fukuchiyama,Fukui,Fukumitsu,Fukuroi,Funabashi,Furano,Furubira,Fusa,Gojo,Gotsu,Gubochi,Gujo,Haibara,Hakata,Hakone,Hakusan,Hamada,Hamamatsu,Hanamaki,Handa,Haneda,Hara,Hashimoto,Hasuda,Hatsukaichi,Hekinan,Hibiki,Hida,Higashi,Hioki,Hirakata,Hirara,Hirogawa,Hisai,Hitachi,Hitachinaka,Hitoyoshi,Hofu,Hokota,Honjo,Horyuji,Ibusuki,Ichihara,Ichikawa,Ichinomiya,Iida,Iizuka,Imabari,Imari,Ina,Inabe,Inawashiro,Inuyama,Ioujima,Ise,Isehara,Ishibashi,Ishikawa,Ishinomaki,Ito,Itoigawa,Iwade,Iwai,Iwakura,Iwakuni,Iwamura,Izumi,Izumisano,Izumozaki,Izumo,Joetsu,Joyo,Kada,Kaizuka,Kakamigahara,Kakegawa,Kamakura,Kamigori,Kamo,Kanaya,Kanegasaki,Kani,Kanonji,Kanra,Kasai,Kasama,Kashiba,Kashiwa,Kasugai,Kasumi,Katori,Katsuyama,Kawachinagano,Kawagoe,Kawaguchi,Kawai,Kawanishi,Kawasaki,Kazo,Keihoku,Kibichuo,Kimitsu,Kitakami,Kitsuki,Kiyama,Kiyosu,Kizu,Kobe,Kochi,Koga,Koguchi,Kosai,Koshi,Koshigaya,Kozakai,Kozuki,Kumagaya,Kumano,Kumatori,Kurashiki,Kurihara,Kurobe,Kuroishi,Kuwana,Kuzumaki,Maebashi,Maizuru,Makurazaki,Matsubara,Matsue,Matsuida,Matsuyama,Minakuchi,Minano,Minobu,Minoh,Mino,Mira,Misaki,Misawa,Mishima,Mito,Miura,Miyagawa,Miyakonojo,Miyama,Miyashiro,Miyata,Miyazu,Mizunami,Moka,Mombetsu,Moriya,Muko,Murakami,Muro,Mutsu,Nabari,Nagahama,Nagai,Nagaoka,Nagara,Nagasaki,Nagawa,Naha,Naka,Nakamura,Nakanojo,Namerikawa,Nanao,Narashi,Narita,Nasu,Natori,Naze,Nemuro,Niigata,Niihama,Nikko,Ninohe,Nirasaki,Nishio,Nishiwaki,Nitta,Nobeoka,Noboribetsu,Noda,Nogata,Nohechi,Noshiro,Obama,Obi,Obihiro,Odate,Ogaki,Ogawa,Oguchi,Oguni,Okaya,Okayama,Okazaki,Okegawa,Okutama,Omuta,Onan,Onoda,Otaki,Otaru,Otsu,Owase,Oya,Oyama,Oyodo,Rifu,Rumoi,Sabae,Sadamatsu,Sagara,Saijo,Saitama,Sakai,Sakata,Sakurai,Sano,Sasebo,Satsuma,Sendai,Shibetsu,Shibukawa,Shibushi,Shichinohe,Shimoda,Shimonoseki,Shingu,Shinjo,Shinonsen,Shintoku,Shirakawa,Shiso,Shizuoka,Shobara,Shunan,Sodegaura,Soka,Soma,Sumoto,Susaki,Suzaka,Suzen,Tabata,Tabuse,Tado,Taisha,Tajima,Takagi,Takahagi,Takahama,Takahashi,Takaoka,Takarazuka,Takasago,Takatsuki,Takayama,Takeno,Takerubo,Takefu,Tamano,Tamba,Tanabe,Tanashi,Tanba,Tendo,Toba,Toki,Tokoname,Tokorozawa,Tomakomai,Tome,Tomi,Tomigusuku,Tomonoura,Tottori,Toyama,Toyohashi,Toyokawa,Toyoma,Toyono,Toyosaka,Toyota,Toyo,Tsu,Tsubame,Tsubata,Tsuchiura,Tsuga,Tsuruga,Tsuruoka,Tsuyama,Ube,Uchihara,Ueda,Uji,Ujiyamada,Uma,Uozu,Urahama,Ureshino,Ushiku,Uwajima,Wajima,Wakasa,Wakayama,Wakkanai,Yabu,Yachiyo,Yaita,Yamagata,Yamakita,Yamamoto,Yamanashi,Yamanouchi,Yamasaki,Yamato,Yamatokoriyama,Yamatsuri,Yanaizu,Yao,Yasawa,Yokkaichi,Yokohama,Yokotachi,Yokote,Yomitan,Yonabaru,Yonago,Yoshida,Yoshikawa,Yoshino,Yoshitomi,Yugawara,Yukuhashi,Zentsuji"""

names = [n.strip() for n in NAME_POOL.split(',') if n.strip()]
used_names = set(s['name'] for s in all_stations if s['name'])
available = [n for n in names if n not in used_names]

import random
random.seed(77)

# For each scattered group, rename the outliers
renames = []

for base_name, group in base_groups.items():
    if len(group) < 2:
        continue
    
    # Calculate spread
    pts = [s['geometry'] for s in group]
    max_d = 0
    for i in range(len(pts)):
        for j in range(i+1, len(pts)):
            d = dist_km(pts[i], pts[j])
            if d > max_d:
                max_d = d
    
    if max_d <= 20:
        continue  # clustered, OK
    
    # This group is scattered. Keep the best (closest to Chuo or most central)
    # and rename the outliers
    if okami_chuo:
        group.sort(key=lambda s: dist_km(s['geometry'], okami_chuo))
    
    # Keep the first 1-2 (closest to center), rename the rest
    keep_n = min(2, len(group))
    
    print(f"  BASE: {base_name} (spread: {max_d:.1f}km, {len(group)} stations)")
    
    for i, s in enumerate(group):
        if i < keep_n:
            print(f"    KEEP: {s['name']:<25s} {s['system']:>7s} {s['line'][:40]:<40s} {dist_km(s['geometry'], okami_chuo):.1f}km" if okami_chuo else f"    KEEP: {s['name']}")
        else:
            # Pick a new name
            new_name = None
            for _ in range(200):
                candidate = random.choice(available)
                if candidate not in used_names:
                    new_name = candidate
                    used_names.add(candidate)
                    available.remove(candidate)
                    break
            if not new_name:
                new_name = f"Station-{len(renames)}"
            
            d = dist_km(s['geometry'], okami_chuo) if okami_chuo else 0
            print(f"    RENAME: {s['name']:<25s} -> {new_name:<20s} {s['system']:>7s} {s['line'][:40]:<40s} {d:.1f}km")
            renames.append((s, new_name))

print(f"\n  Total scattered renames: {len(renames)}")

# Apply renames
for s, new_name in renames:
    if s['source'] == 'OR':
        or_stations.at[s['idx'], 'name_en'] = new_name
    elif s['source'] == 'Metro':
        metro_stations.at[s['idx'], 'name_en'] = new_name
    elif s['source'] == 'Private':
        private_stations.at[s['idx'], 'name_en'] = new_name

# Save
or_stations.to_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations', driver='GPKG')
metro_stations.to_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
private_stations.to_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations', driver='GPKG')
print(f"\n  All saved")

# Now re-check clustering
print(f"\n=== RE-CHECK AFTER RENAMES ===\n")
all_stations2 = []
for _, row in or_stations.iterrows():
    all_stations2.append({'name': str(row.get('name_en', '')).strip(), 'geometry': row.geometry})
for _, row in metro_stations.iterrows():
    name = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(row.get('name_en', '')).strip())
    all_stations2.append({'name': name, 'geometry': row.geometry})
for _, row in private_stations.iterrows():
    all_stations2.append({'name': str(row.get('name_en', '')).strip(), 'geometry': row.geometry})

base_groups2 = defaultdict(list)
for s in all_stations2:
    base, suffix = get_base(s['name'])
    if base and len(base) >= 3:
        base_groups2[base].append(s)

still_scattered = []
for base_name, group in base_groups2.items():
    if len(group) < 2:
        continue
    pts = [s['geometry'] for s in group]
    max_d = 0
    for i in range(len(pts)):
        for j in range(i+1, len(pts)):
            d = dist_km(pts[i], pts[j])
            if d > max_d:
                max_d = d
    if max_d > 20:
        still_scattered.append((base_name, max_d, len(group)))

if still_scattered:
    print(f"  Still scattered (>20km):")
    for base_name, max_d, count in sorted(still_scattered, key=lambda x: -x[1]):
        print(f"    {base_name}: {max_d:.1f}km spread, {count} stations")
else:
    print(f"  All name groups are now clustered (<20km spread)")
