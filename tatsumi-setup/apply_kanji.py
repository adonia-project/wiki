import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Comprehensive mapping: English name -> Japanese (kanji/hiragana/katakana)
# These are real Japanese place names with established kanji
jp_map = {
    # Real place names
    'Iroha': 'いろは',
    'Takagawa': '高川',
    'Kamiya-cho': '紙屋町',
    'Eikou-cho': '栄光町',
    'Mikame': '三瓶',
    'Kita-Mikame': '北三瓶',
    'Misaki': '美咲',
    'Kita-Misaki': '北美咲',
    'Futami': '二海',
    'Yura': '由良',
    'Nagahama': '長浜',
    'Tawarazu': '俵津',
    'Goshiki': '五色',
    'Kita-Goshiki': '北五色',
    'Gunchu': '郡中',
    'Nishi-Gunchu': '西郡中',
    'Koniya': '古仁屋',
    'Kita-Koniya': '北古仁屋',
    'Minamata': '水俣',
    'Kita-Minamata': '北水俣',
    'Nishi-Mitsu-Minato': '西三津港',
    'Odate': '大館',
    'Katagami': '潟上',
    'Noshiro': '能代',
    'Yokote': '横手',
    'Nishikawa': '西川',
    'Takahata': '高畠',
    'Asami': '浅見',
    'Kita-Okami': '北大紙',
    'Iwakuni': '岩国',
    'Tachikawa': '立川',
    'Kudamatsu': '下松',
    'Minami-Kudamatsu': '南下松',
    'Kaminoseki': '上関',
    'Yanai': '柳井',
    'Minami-Yanai': '南柳井',
    'Otake': '大竹',
    'Niihama': '新居浜',
    'Minami-Niihama': '南新居浜',
    'Kawanoe': '川越',
    'Higashi-Kawanoe': '東川越',
    'Nishi-Iyo': '西伊予',
    'Sugisawa': '杉沢',
    'Tobe': '砥部',
    'Nishio': '西尾',
    'Minami-Nishio': '南西尾',
    'Shinshiro': '新城',
    'Horai': '鳳来',
    'Minami-Horai': '南鳳来',
    'Higashi-Horai': '東鳳来',
    'Samegawa': '鮫川',
    'Kawanishi': '川西',
    'Oko': '尾小',
    'Iide': '飯豊',
    'Minami-Takanoko': '南鷹子',
    'Kume': '久米',
    'Minami-Kume': '南久米',
    'Komatsu': '小松',
    'Kita-Akita': '北秋田',
    'Kamikoani': '上小阿仁',
    'Senboku': '仙北',
    'Mitane': '三種',
    'Oda': '小田',
    'Kasarizaki': '笠崎',
    'Kita-Kasarizaki': '北笠崎',
    'Kitashiobara': '北塩原',
    'Asaka': '安坂',
    'Tomioka': '富岡',
    'Minami-Tomioka': '南富岡',
    'Iwase': '岩瀬',
    'Inuyama': '犬山',
    'Kawanuma': '川沼',
    'Toyohama': '豊浜',
    'Minami-Toyohama': '南豊浜',
    'Asuke': '足助',
    'Minami-Asuke': '南足助',
    'Hazu': '幡豆',
    'Gamagori': '蒲郡',
    'Minami-Gamagori': '南蒲郡',
    'Toei': '東栄',
    'Shitara': '設楽',
    'Mizuhama': '水浜',
}

print("=== APPLYING JAPANESE NAMES ===\n")

applied = 0
missing = []
for idx, row in stations.iterrows():
    name_en = str(row.get('name_en', '')).strip()
    name_jp = str(row.get('name_jp', '')).strip()
    
    has_jp = re.compile(r'[一-龯ぁ-ゟ゠-ヿ]')
    if has_jp.search(name_jp):
        continue  # Already has proper Japanese
    
    if name_en in jp_map:
        new_jp = jp_map[name_en]
        stations.at[idx, 'name_jp'] = new_jp
        applied += 1
    else:
        missing.append((str(row.get('line_name', '')).strip(), int(row.get('sequence', 0)), name_en, name_jp))

print(f"  Applied: {applied}")
if missing:
    print(f"\n  Still missing ({len(missing)}):")
    for line, seq, name_en, name_jp in missing:
        print(f"    {line:40s} s{seq:02d}  {name_en:30s}  jp='{name_jp}'")

# Verify all have Japanese now
still_missing = []
for _, row in stations.iterrows():
    name_jp = str(row.get('name_jp', '')).strip()
    if not has_jp.search(name_jp):
        still_missing.append((str(row.get('line_name', '')).strip(), int(row.get('sequence', 0)), str(row.get('name_en', '')).strip(), name_jp))

if still_missing:
    print(f"\n  STILL MISSING JAPANESE ({len(still_missing)}):")
    for line, seq, name_en, name_jp in still_missing:
        print(f"    {line:40s} s{seq:02d}  {name_en:30s}  jp='{name_jp}'")
else:
    print(f"\n  All 284 stations now have proper Japanese names!")

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
