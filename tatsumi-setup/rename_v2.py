import geopandas as gpd
import sys, random
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_stations = gpd.read_file(metro_path)

# Real Japanese place names — cities, towns, districts from across Japan
# Using ACTUAL names, not generated combinations
REAL_NAMES = """Abiko,Aburatsubo,Ageo,Akishima,Amagi,Amami,Anamizu,Anjo,Aomori,Arao,Asago,Asahi,Asahikawa,Asakayama,Asuke,Atami,Atsugi,Ayabe,Ayakawa,
Bingo,Chidorihama,Chigasaki,Chita,Chofu,Choshi,Chuo,Daito,Echigo,Echizen,Ena,Enzan,Fujieda,Fujiidera,Fujikawaguchiko,Fujimi,Fujinomiya,Fujioka,Fujisawa,Fukaya,Fukuchi,Fukuchiyama,Fukui,Fukumitsu,Fukuroi,Fukushima,Funabashi,Furano,Furubira,Fusa,Gojo,Gotsu,Gubochi,Gunma,Gujo,Haibara,Hakata,Hakone,Hakusan,Hamada,Hamamatsu,Hanamaki,Handa,Haneda,Hara,Hashimoto,Hasuda,Hatsukaichi,Hekinan,Hibiki,Hida,Higashi,Hioki,Hirakata,Hirara,Hirogawa,Hisai,Hitachi,Hitachinaka,Hitoyoshi,Hofu,Hokota,Honjo,Horyuji,Ibusuki,Ichihara,Ichikawa,Ichinomiya,Iida,Iizuka,Imabari,Imari,Ina,Inabe,Inawashiro,Inuyama,Ioujima,Ise,Isehara,Ishibashi,Ishikawa,Ishinomaki,Ito,Itoigawa,Iwade,Iwai,Iwakura,Iwakuni,Iwamura,Izumi,Izumisano,Izumozaki,Izumo,Joetsu,Joyo,Kada,Kaizuka,Kakamigahara,Kakegawa,Kamakura,Kamigori,Kamo,Kanaya,Kanda,Kanegasaki,Kani,Kanonji,Kanra,Kasai,Kasama,Kashiba,Kashiwa,Kasugai,Kasumi,Katori,Katsuyama,Kawachinagano,Kawagoe,Kawaguchi,Kawai,Kawanishi,Kawasaki,Kazo,Keihoku,Kibichuo,Kimitsu,Kitakami,Kitsuki,Kiyama,Kiyosu,Kizu,Kobe,Kochi,Koga,Koguchi,Kosai,Koshi,Koshigaya,Kozakai,Kozuki,Kuantan,Kumagaya,Kumano,Kumatori,Kurashiki,Kurihara,Kurobe,Kuroishi,Kuwana,Kuwana,Kuzumaki,Maebashi,Maizuru,Makurazaki,Matsubara,Matsue,Matsuida,Matsuyama,Minakuchi,Minano,Minobu,Minoh,Mino,Mira,Misaki,Misawa,Mishima,Mito,Miura,Miyagawa,Miyakonojo,Miyama,Miyashiro,Miyata,Miyazu,Mizunami,Moka,Mombetsu,Moriya,Mori,Muko,Murakami,Muro,Mutsu,Nabari,Nagahama,Nagai,Nagaoka,Nagara,Nagasaki,Nagawa,Nagoya,Naha,Naka,Nakamura,Nakanojo,Namerikawa,Nanao,Narashi,Narita,Nasu,Natori,Naze,Nemuro,Niigata,Niihama,Niihama,Nikko,Ninohe,Nirasaki,Nishio,Nishiwaki,Nitta,Nobeoka,Noboribetsu,Noda,Nogata,Nohechi,Noshiro,Obama,Obi,Obihiro,Odate,Ogaki,Ogawa,Oguchi,Oguni,Okaya,Okayama,Okazaki,Okegawa,Oku,Okutama,Omuta,Onan,Onoda,Otaki,Otaru,Otsu,Owase,Oya,Oyama,Oyodo,Rifu,Rumoi,Sabae,Sadamatsu,Sagara,Saijo,Saitama,Sakai,Sakata,Sakurai,Sano,Sasebo,Satsuma,Sendai,Shibetsu,Shibukawa,Shibushi,Shichinohe,Shimo,Shimoda,Shimonoseki,Shingu,Shinjo,Shinonsen,Shintoku,Shirakawa,Shiso,Shizuoka,Shobara,Shunan,Sodegaura,Soka,Soma,Sumoto,Susaki,Suzaka,Suzen,Tabata,Tabuse,Tado,Taisha,Tajima,Takagi,Takahagi,Takahama,Takahashi,Takaoka,Takarazuka,Takasago,Takatsuki,Takayama,Takeno,Takerubo,Takefu,Tamano,Tamba,Tanabe,Tanashi,Tanba,Tendo,Toba,Toki,Tokoname,Tokorozawa,Tomakomai,Tome,Tomi,Tomigusuku,Tomonoura,Tottori,Toyama,Toyohashi,Toyokawa,Toyoma,Toyono,Toyosaka,Toyota,Toyo,Tsu,Tsubame,Tsubata,Tsuchiura,Tsuga,Tsuruga,Tsuruoka,Tsuyama,Ube,Uchihara,Ueda,Uji,Ujiyamada,Uma,Uozu,Urahama,Ureshino,Ushiku,Uwajima,Wajima,Wakasa,Wakayama,Wakkanai,Yabu,Yachiyo,Yaita,Yamagata,Yamakita,Yamamoto,Yamanashi,Yamanouchi,Yamasaki,Yamato,Yamatokoriyama,Yamatsuri,Yanaizu,Yao,Yasawa,Yokkaichi,Yokohama,Yokotachi,Yokote,Yomitan,Yonabaru,Yonago,Yoshida,Yoshikawa,Yoshino,Yoshitomi,Yugawara,Yukuhashi,Zentsuji"""

# Parse into list
names = [(n.strip(), None) for n in REAL_NAMES.split(',') if n.strip()]
# Remove duplicates
seen = set()
unique = []
for n, _ in names:
    if n not in seen:
        seen.add(n)
        unique.append(n)

print(f"Pool: {len(unique)} unique real Japanese place names")

# Also use real Japanese suffixes
SUFFIXES = ['', '-cho', '-machi', '-mura', '-hara', '-no', '-da', '-hama', '-ura',
            '-yama', '-mori', '-oka', '-saki', '-bashi', '-gawa', '-tani', '-sawa',
            '-go', '-zato', '-minato', '-ki', '-ba', '-tsu', '-kuchi', '-mae',
            '-kita', '-minami', '-higashi', '-nishi', '-shita', '-ue', '-naka']

random.seed(2026)
used = set()

# Preserve hub names
for _, row in stations.iterrows():
    if row.get('is_hub'):
        n = str(row.get('name_en', '')).strip()
        if n:
            used.add(n)

def gen():
    for _ in range(2000):
        base = random.choice(unique)
        suf = random.choice(SUFFIXES)
        name = base + suf if suf else base
        if name not in used and len(name) > 2:
            used.add(name)
            return name
    return None

# Regenerate non-hub names
count = 0
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    name = gen()
    if name:
        stations.at[idx, 'name_en'] = name
        count += 1

print(f"Renamed {count} non-hub stations")
print(f"Unique: {len(stations['name_en'].unique())}")

# Check dupes
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
print(f"Duplicates: {len(dups)}")
for n, c in dups.items():
    rows = stations[stations['name_en'] == n]
    pts = [(r['line_name'], r['sequence'], r.geometry) for _, r in rows.iterrows()]
    import math
    dx = (pts[0][2].x - pts[1][2].x) * 106.5
    dy = (pts[0][2].y - pts[1][2].y) * 111.0
    d = math.sqrt(dx**2 + dy**2)
    print(f"  {n} ({c}x, {d:.2f}km apart)")

# Count name diversity
from collections import Counter
bases = []
for name in stations['name_en'].dropna():
    for suf in SUFFIXES:
        if name.endswith(suf) and len(suf) > 0:
            bases.append(name[:-len(suf)])
            break
    else:
        bases.append(name)
bc = Counter(bases)
print(f"\nMost common base names (top 10):")
for b, c in bc.most_common(10):
    print(f"  {b}: {c}")

stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\nSaved to {stations_path}")
