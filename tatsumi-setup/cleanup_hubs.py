import geopandas as gpd
import pandas as pd
import sys
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(path)
wards = gpd.read_file(wards_path)
muni = gpd.read_file(muni_gpkg)

print(f"Loaded {len(stations)} stations")

# Step 1: Remove duplicate hub stations on the same line within 500m
print("\n=== DEDUPLICATING HUB STATIONS ===")
to_remove = set()
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    indices = list(line_st.index)
    for i in range(len(indices)):
        if indices[i] in to_remove:
            continue
        for j in range(i+1, len(indices)):
            if indices[j] in to_remove:
                continue
            d = stations.at[indices[i], 'geometry'].distance(stations.at[indices[j], 'geometry'])
            if d < 0.003:  # within 300m
                # Keep the one with more lines (hub), remove the other
                name_i = str(stations.at[indices[i], 'name_en'])
                name_j = str(stations.at[indices[j], 'name_en'])
                # If names are the same, remove the duplicate
                if name_i == name_j:
                    to_remove.add(indices[j])
                    print(f"  DUP: {lc} {name_j} at seq {stations.at[indices[j], 'sequence']}")

stations = stations.drop(list(to_remove)).reset_index(drop=True)
print(f"Removed {len(to_remove)} duplicates")

# Step 2: Rename "Okami" hub stations to proper names based on ward
print("\n=== RENAMING 'Okami' HUB STATIONS ===")

# Ward lookup
ward_geoms = {}
for _, row in wards.iterrows():
    ward_geoms[row['ward']] = row.geometry

# Muni lookup (for suburban)
muni_geoms = {}
for _, row in muni.iterrows():
    muni_geoms[row['Name']] = row.geometry

# Name pool for hub stations (geographic, not generic)
hub_names = [
    ("Kasumigaseki", "霞が関"), ("Shimbashi", "新橋"), ("Toranomon", "虎ノ門"),
    ("Uchisaiwaicho", "内幸町"), ("Sakuradamon", "桜田門"), ("Babasakimon", "馬場先門"),
    ("Kandabashi", "神田橋"), ("Nijubashi", "二重橋"), ("Sotobori", "外堀"),
    ("Hanzomon", "半蔵門"), ("Kioicho", "紀尾井町"), ("Nagatacho", "永田町"),
    ("Tameikesannoh", "溜池山王"), ("Kokkai", "国会"), ("Roppongi", "六本木"),
    ("Akasaka", "赤坂"), ("Yotsuya", "四谷"), ("Yotsuya-sanchome", "四谷三丁目"),
    ("Ichigaya", "市谷"), ("Iidabashi", "飯田橋"), ("Kudanshita", "九段下"),
    ("Jimbocho", "神保町"), ("Ochanomizu", "御茶ノ水"), ("Awajicho", "淡路町"),
    ("Ogawamachi", "小川町"), ("Shin-Ochanomizu", "新御茶ノ水"),
    ("Kasuga", "春日"), ("Koraku", "後楽"), ("Suidobashi", "水道橋"),
    ("Ikebukuro", "池袋"), ("Mejiro", "目白"), ("Takadanobaba", "高田馬場"),
    ("Shin-Okubo", "新大久保"), ("Okubo", "大久保"), ("Seibu-Shinjuku", "西武新宿"),
    ("Yoyogi", "代々木"), ("Sangenjaya", "三軒茶屋"), ("Shibuya", "渋谷"),
    ("Ebisu", "恵比寿"), ("Meguro", "目黒"), ("Gotanda", "五反田"),
    ("Osaki", "大崎"), ("Shinagawa", "品川"), ("Kitashinagawa", "北品川"),
    ("Sengakuji", "泉岳寺"), ("Takanawa", "高輪"), ("Hamamatsucho", "浜松町"),
    ("Daimon", "大門"), ("Shibaura", "芝浦"), ("Tamachi", "田町"),
    ("Mita", "三田"), ("Onarimon", "御成門"), ("Shibakoen", "芝公園"),
    ("Dobashi", "土橋"), ("Hatchobori", "八丁堀"), ("Tsukiji", "築地"),
    ("Shintomicho", "新富町"), ("Kyobashi", "京橋"), ("Ginza", "銀座"),
    ("Higashi-Ginza", "東銀座"), ("Shiodome", "汐留"), ("Takeshiba", "竹芝"),
    ("Hinode", "日之出"), ("Hamacho", "浜町"), ("Ningyocho", "人形町"),
    ("Suitengumae", "水天宮前"), ("Kiyosumi", "清澄"), ("Monzen-Nakacho", "門前仲町"),
    ("Etchujima", "越中島"), (" Toyosu", "豊洲"), ("Tsukishima", "月島"),
    ("Kachidoki", "勝どき"), ("Harumi", "晴海"), ("Odaiba", "お台場"),
    ("Ariake", "有明"), ("Tokyo Teleport", "テレポート"),
    ("Ryogoku", "両国"), ("Kinshicho", "錦糸町"), ("Yotsugi", "四ツ木"),
    ("Keisei-Tateishi", "京成立石"), ("Aoto", "青戸"), ("Shibamata", "柴又"),
    ("Nishiarai", "西新井"), ("Kosuge", "小舌"), ("Umejima", "梅島"),
    ("Nishi-Ogawa", "西小川"), ("Senju", "千住"), ("Akatsuki", "暁"),
    ("Karuizawa", "軽井沢"), ("Nakata", "中田"), ("Takanawa", "高輪"),
    ("Kajiyacho", "鍛冶屋町"), ("Gofukubashi", "呉服橋"), ("Hirakawa", "平川"),
    ("Kikyo", "桔梗"), ("Koume", "小梅"), ("Tsukishima", "月島"),
    ("Sarue", "猿江"), ("Senda", "千駄"), ("Matsudo", "松戸"),
    ("Kogane", "黄金"), ("Fujimi", "富士見"), ("Midori", "緑"),
    ("Hana", "花"), ("Yuki", "雪"), ("Tsuki", "月"),
    ("Kaze", "風"), ("Kumo", "雲"), ("Ame", "雨"),
    ("Niji", "虹"), ("Shiranui", "不知火"), ("Ryusei", "流星"),
    ("Hokuto", "北斗"), ("Nankyoku", "南極"), ("Seiza", "星座"),
    ("Hoshi", "星"), ("Inazuma", "稲妻"), ("Kaminari", "雷"),
    ("Tsubame", "燕"), ("Hato", "鳩"), ("Taka", "鷹"),
    ("Washi", "鷲"), ("Tsuru", "鶴"), ("Kame", "亀"),
    ("Koi", "鯉"), ("Fugu", "河豚"), ("Tako", "蛸"),
    ("Ika", "烏賊"), ("Saba", "鯖"), ("Sake", "鮭"),
    ("Maguro", "鮪"), ("Uni", "海栗"), ("Awabi", "鮑"),
    ("Sazae", "榔"), ("Hotate", "帆立"), ("Hamaguri", "蛤"),
    ("Asari", "浅蜊"), ("Shijimi", "蜆"),
]

# Get used names
used = set()
for _, row in stations.iterrows():
    used.add(str(row.get('name_en', '')))

available_hubs = [(en, jp) for en, jp in hub_names if en.strip() not in used]
import random
random.seed(99)
random.shuffle(available_hubs)

renamed = 0
for idx, row in stations.iterrows():
    name = str(row.get('name_en', ''))
    if name == 'Okami':
        # Find the ward
        pt = row.geometry
        ward = None
        for wname, wgeom in ward_geoms.items():
            if pt.within(wgeom) or pt.touches(wgeom):
                ward = wname
                break
        
        if ward and ward != 'Okami':
            # Use ward name
            new_name = ward
            new_jp = ward
        else:
            # Use a name from the pool
            if len(available_hubs) > 0:
                new_name, new_jp = available_hubs.pop()
            else:
                # Fallback: use line code + direction
                lc = str(row.get('line_code', '')).strip()
                new_name = f'{lc}-Junction'
                new_jp = new_name
        
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_jp
        renamed += 1
        print(f"  {row.get('station_id', '')}: Okami -> {new_name}")

print(f"Renamed {renamed} 'Okami' stations")

# Fix sequences
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

# Print hub summary
print("\n=== HUB STATIONS (multi-line) ===")
name_lines = {}
for _, row in stations.iterrows():
    name = str(row.get('name_en', ''))
    lc = str(row.get('line_code', '')).strip()
    if name not in name_lines:
        name_lines[name] = set()
    name_lines[name].add(lc)

hub_count = 0
for name, lcs in sorted(name_lines.items()):
    if len(lcs) >= 2:
        print(f"  {name}: {', '.join(sorted(lcs))}")
        hub_count += 1
print(f"Total hubs: {hub_count}")

print(f"\nTotal stations: {len(stations)}")
stations.to_file(path, driver='GPKG')
print("Saved")
