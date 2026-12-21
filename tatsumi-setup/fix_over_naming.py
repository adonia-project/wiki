import geopandas as gpd
import sys, math, random
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Get municipality centroids
from collections import defaultdict
mun_centroids = {}
for _, row in or_stations.iterrows():
    mun = str(row.get('municipality', '')).strip()
    if mun and mun != 'Okami':
        if mun not in mun_centroids:
            mun_centroids[mun] = []
        mun_centroids[mun].append((row.geometry.x, row.geometry.y))

for mun in mun_centroids:
    pts = mun_centroids[mun]
    avg_x = sum(p[0] for p in pts) / len(pts)
    avg_y = sum(p[1] for p in pts) / len(pts)
    mun_centroids[mun] = (avg_x, avg_y)

# Pool of real Japanese place names for stations that shouldn't have town names
REAL_NAMES = """Abiko,Aburatsubo,Ageo,Akishima,Amagi,Amami,Anamizu,Anjo,Aomori,Arao,Asago,Asahi,Asahikawa,Asakayama,Asuke,Atami,Atsugi,Ayabe,Ayakawa,
Bingo,Chidori,Chigasaki,Chita,Chofu,Choshi,Chuo,Daito,Echigo,Echizen,Ena,Enzan,Fujieda,Fujiidera,Fujikawaguchiko,Fujimi,Fujinomiya,Fujioka,Fujisawa,Fukaya,Fukuchi,Fukuchiyama,Fukui,Fukumitsu,Fukuroi,Funabashi,Furano,Furubira,Fusa,Gojo,Gotsu,Gubochi,Gunma,Gujo,Haibara,Hakata,Hakone,Hakusan,Hamada,Hamamatsu,Hanamaki,Handa,Haneda,Hara,Hashimoto,Hasuda,Hatsukaichi,Hekinan,Hibiki,Hida,Higashi,Hioki,Hirakata,Hirara,Hirogawa,Hisai,Hitachi,Hitachinaka,Hitoyoshi,Hofu,Hokota,Honjo,Horyuji,Ibusuki,Ichihara,Ichikawa,Ichinomiya,Iida,Iizuka,Imabari,Imari,Ina,Inabe,Inawashiro,Inuyama,Ioujima,Ise,Isehara,Ishibashi,Ishikawa,Ishinomaki,Ito,Itoigawa,Iwade,Iwai,Iwakura,Iwakuni,Iwamura,Izumi,Izumisano,Izumozaki,Izumo,Joetsu,Joyo,Kada,Kaizuka,Kakamigahara,Kakegawa,Kamakura,Kamigori,Kamo,Kanaya,Kanda,Kanegasaki,Kani,Kanonji,Kanra,Kasai,Kasama,Kashiba,Kashiwa,Kasugai,Kasumi,Katori,Katsuyama,Kawachinagano,Kawagoe,Kawaguchi,Kawai,Kawanishi,Kawasaki,Kazo,Keihoku,Kibichuo,Kimitsu,Kitakami,Kitsuki,Kiyama,Kiyosu,Kizu,Kobe,Kochi,Koga,Koguchi,Kosai,Koshi,Koshigaya,Kozakai,Kozuki,Kumagaya,Kumano,Kumatori,Kurashiki,Kurihara,Kurobe,Kuroishi,Kuwana,Kuzumaki,Maebashi,Maizuru,Makurazaki,Matsubara,Matsue,Matsuida,Matsuyama,Minakuchi,Minano,Minobu,Minoh,Mino,Mira,Misaki,Misawa,Mishima,Mito,Miura,Miyagawa,Miyakonojo,Miyama,Miyashiro,Miyata,Miyazu,Mizunami,Moka,Mombetsu,Moriya,Muko,Murakami,Muro,Mutsu,Nabari,Nagahama,Nagai,Nagaoka,Nagara,Nagasaki,Nagawa,Naha,Naka,Nakamura,Nakanojo,Namerikawa,Nanao,Narashi,Narita,Nasu,Natori,Naze,Nemuro,Niigata,Niihama,Nikko,Ninohe,Nirasaki,Nishio,Nishiwaki,Nitta,Nobeoka,Noboribetsu,Noda,Nogata,Nohechi,Noshiro,Obama,Obi,Obihiro,Odate,Ogaki,Ogawa,Oguchi,Oguni,Okaya,Okayama,Okazaki,Okegawa,Okutama,Omuta,Onan,Onoda,Otaki,Otaru,Otsu,Owase,Oya,Oyama,Oyodo,Rifu,Rumoi,Sabae,Sadamatsu,Sagara,Saijo,Saitama,Sakai,Sakata,Sakurai,Sano,Sasebo,Satsuma,Sendai,Shibetsu,Shibukawa,Shibushi,Shichinohe,Shimoda,Shimonoseki,Shingu,Shinjo,Shinonsen,Shintoku,Shirakawa,Shiso,Shizuoka,Shobara,Shunan,Sodegaura,Soka,Soma,Sumoto,Susaki,Suzaka,Suzen,Tabata,Tabuse,Tado,Taisha,Tajima,Takagi,Takahagi,Takahama,Takahashi,Takaoka,Takarazuka,Takasago,Takatsuki,Takayama,Takeno,Takerubo,Takefu,Tamano,Tamba,Tanabe,Tanashi,Tanba,Tendo,Toba,Toki,Tokoname,Tokorozawa,Tomakomai,Tome,Tomi,Tomigusuku,Tomonoura,Tottori,Toyama,Toyohashi,Toyokawa,Toyoma,Toyono,Toyosaka,Toyota,Toyo,Tsu,Tsubame,Tsubata,Tsuchiura,Tsuga,Tsuruga,Tsuruoka,Tsuyama,Ube,Uchihara,Ueda,Uji,Ujiyamada,Uma,Uozu,Urahama,Ureshino,Ushiku,Uwajima,Wajima,Wakasa,Wakayama,Wakkanai,Yabu,Yachiyo,Yaita,Yamagata,Yamakita,Yamamoto,Yamanashi,Yamanouchi,Yamasaki,Yamato,Yamatokoriyama,Yamatsuri,Yanaizu,Yao,Yasawa,Yokkaichi,Yokohama,Yokotachi,Yokote,Yomitan,Yonabaru,Yonago,Yoshida,Yoshikawa,Yoshino,Yoshitomi,Yugawara,Yukuhashi,Zentsuji"""

names = [n.strip() for n in REAL_NAMES.split(',') if n.strip()]
seen = set()
unique_pool = []
for n in names:
    if n not in seen:
        seen.add(n)
        unique_pool.append(n)

random.seed(999)
used_names = set(stations['name_en'].tolist())

# Carl's specific changes — don't touch these
carl_names = {'Ame-ko','Shimohoo-ko','Yuki-ko','Shimokuri-ko','Fukuroi','Kasumi-ko',
              'Fujisato','Minami-Akita','Takasugi','Nishi-Yokote','Yokote-shi',
              'Tarekubo','Tabata'}

def gen_name():
    for _ in range(2000):
        base = random.choice(unique_pool)
        if base not in used_names and len(base) >= 3:
            used_names.add(base)
            return base
    return None

# Step 1: Group stations by nearest municipality
print("=== GROUPING STATIONS BY MUNICIPALITY ===\n")

mun_stations = defaultdict(list)
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    
    # Find nearest municipality
    min_d = 999
    nearest_mun = ''
    for mun, (cx, cy) in mun_centroids.items():
        d = dist_km(pt, type(pt)(cx, cy))
        if d < min_d:
            min_d = d
            nearest_mun = mun
    
    if min_d < 5 and nearest_mun:
        # Check if this station already has the municipality name
        has_mun = nearest_mun.lower() in name.lower() or nearest_mun.replace('-', '').lower() in name.lower().replace('-', '')
        mun_stations[nearest_mun].append({
            'idx': idx, 'name': name, 'dist': min_d, 'line': line, 'seq': seq,
            'has_mun': has_mun, 'pt': pt
        })

# Step 2: For each municipality, keep only 1-2 stations with the town name
# Rename the rest to unique place names
print("=== FIXING OVER-NAMED MUNICIPALITIES ===\n")

renamed = 0
for mun in sorted(mun_stations.keys()):
    entries = sorted(mun_stations[mun], key=lambda x: x['dist'])
    mun_named = [e for e in entries if e['has_mun']]
    
    if len(mun_named) <= 2:
        continue  # OK — only 1-2 stations with the town name
    
    # Keep the 2 closest, rename the rest
    keep = set(e['idx'] for e in mun_named[:2])
    
    print(f"  {mun} ({len(mun_named)} stations with town name, keeping 2):")
    for e in mun_named:
        if e['idx'] in keep:
            print(f"    KEEP: {e['line']:40s} s{e['seq']:02d}  {e['name']:25s}  ({e['dist']:.1f}km)")
        else:
            # Skip Carl's specific changes
            if e['name'] in carl_names:
                print(f"    SKIP (Carl's): {e['line']:40s} s{e['seq']:02d}  {e['name']}")
                continue
            # Skip peak names
            if 'dake' in e['name'].lower():
                print(f"    SKIP (peak): {e['line']:40s} s{e['seq']:02d}  {e['name']}")
                continue
            # Skip -ko (lake) names
            if e['name'].endswith('-ko'):
                print(f"    SKIP (lake): {e['line']:40s} s{e['seq']:02d}  {e['name']}")
                continue
            
            new_name = gen_name()
            if new_name:
                print(f"    RENAME: {e['line']:40s} s{e['seq']:02d}  {e['name']:25s} -> {new_name}")
                stations.at[e['idx'], 'name_en'] = new_name
                renamed += 1

print(f"\n  Renamed {renamed} stations back to unique names")

# Check duplicates
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
print(f"  Duplicates: {len(dups)}")
for n, c in dups.items():
    rows = stations[stations['name_en'] == n]
    pts = [(r, r.geometry) for _, r in rows.iterrows()]
    if len(pts) >= 2:
        d = dist_km(pts[0][1], pts[1][1])
        print(f"    {n} ({c}x, {d:.2f}km apart)")

stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\n  Saved to {stations_path}")
