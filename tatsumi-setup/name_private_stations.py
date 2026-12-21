import geopandas as gpd
from shapely.geometry import Point
import sys, math, random
sys.stdout.reconfigure(encoding='utf-8')

# Load data
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

metro_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
metro_stations = gpd.read_file(metro_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Get Okami Chuo reference
okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

# Creative name pools - will be used for non-hub stations
name_pool = [
    ('Azumi', '安住'), ('Botan', '牡丹'), ('Hana', '花'), ('Hotaru', '蛍'),
    ('Kagami', '鏡'), ('Kiku', '菊'), ('Koharu', '小春'), ('Kotomi', '琴美'),
    ('Mizuki', '水月'), ('Nagi', '凪'), ('Rin', '林'), ('Sana', '佐奈'),
    ('Satsuki', '皐月'), ('Shinon', '紫苑'), ('Sora', '空'), ('Sumire', '菫'),
    ('Takumi', '匠'), ('Tsubaki', '椿'), ('Tsukasa', '司'), ('Wakaba', '若葉'),
    ('Yui', '結'), ('Akira', '明'), ('Hoshi', '星'), ('Aki', '秋'),
]
suffixes = ['-hara', '-dani', '-sawa', '-ki', '-go', '-zato', '-bashi', '-yama', '-no', '-ba', '-saki', '-hama', '-ura', '-mori', '-oka']

random.seed(42)
used_names = set()

def get_creative_name(line, seq, d_center, ward):
    # Build unique name from pool
    while True:
        base, kanji = random.choice(name_pool)
        suffix = random.choice(suffixes)
        en = base + suffix
        jp = kanji + {'-hara':'原', '-dani':'谷', '-sawa':'沢', '-ki':'木', '-go':'郷',
                      '-zato':'座', '-bashi':'橋', '-yama':'山', '-no':'野', '-ba':'場',
                      '-saki':'崎', '-hama':'浜', '-ura':'浦', '-mori':'森', '-oka':'岡'}[suffix]
        if en not in used_names:
            used_names.add(en)
            return en, jp

print("=== NAMING 392 PRIVATE RAILWAY STATIONS ===\n")
named_count = 0

for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    is_hub = bool(row.get('is_hub', False))
    pt = row.geometry
    d_center = dist_km(pt, okami_chuo) if okami_chuo else 0
    
    # For hubs, use existing OR/Metro station name
    if is_hub:
        or_name = str(row.get('or_interchange', '')).strip() if row.get('or_interchange') else ''
        metro_name = str(row.get('metro_interchange', '')).strip() if row.get('metro_interchange') else ''
        
        if or_name:
            # Find OR station to get kanji
            for _, orow in or_stations.iterrows():
                if str(orow.get('name_en', '')).strip() == or_name:
                    stations.at[idx, 'name_en'] = or_name
                    stations.at[idx, 'name_jp'] = str(orow.get('name_jp', or_name)).strip()
                    break
            else:
                stations.at[idx, 'name_en'] = or_name
                stations.at[idx, 'name_jp'] = or_name
        elif metro_name:
            for _, mrow in metro_stations.iterrows():
                if str(mrow.get('name_en', '')).strip() == metro_name:
                    stations.at[idx, 'name_en'] = metro_name
                    stations.at[idx, 'name_jp'] = str(mrow.get('name_jp', metro_name)).strip()
                    break
            else:
                stations.at[idx, 'name_en'] = metro_name
                stations.at[idx, 'name_jp'] = metro_name
    else:
        ward = str(row.get('ward', '')).strip() if row.get('ward') else ''
        en, jp = get_creative_name(line, seq, d_center, ward)
        stations.at[idx, 'name_en'] = en
        stations.at[idx, 'name_jp'] = jp
    
    named_count += 1

print(f"  Named {named_count} stations")
print(f"  Hub stations: {sum(1 for _ in stations.iterrows() if stations.at[_[0], 'is_hub'])}")
print(f"  Unique names: {len(set(stations['name_en'].tolist()))}")

# Check for duplicates
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
if len(dups) > 0:
    print(f"\n  WARNING: {len(dups)} duplicate names:")
    for name, count in dups.items():
        print(f"    {name}: {count}")
else:
    print("  No duplicates!")

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\nSaved to {stations_path}")
