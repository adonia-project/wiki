import geopandas as gpd, sys
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Original station names by station_id (from the earlier audit output)
# These are the names Carl typed himself — they must NOT be changed
original_names = {
    # Line A
    'A01': ('Hozumi-Oiwake', '穂積追分'),
    'A02': ('Hon-Kitahama', '本北浜'),
    'A03': ('Hiyori-cho', '日和町'),
    'A04': ('Koen-Minami', '公園南'),
    'A05': ('Asahimachi-chuo', '旭町中央'),
    'A06': ('Mugishima-guchi', '麦島口'),
    'A07': ('Nagashima-Honcho', '長島本町'),
    'A08': ('Tamashima Kitaguchi', '玉島北口'),
    'A09': ('Iroha', '彩華'),
    'A10': ('Tomita', '富田'),
    'A11': ('Asahijima', '旭島'),
    'A12': ('Kairyugawa', '海龍川'),
    'A13': ('Takagawa', '高川'),
    'A14': ('Isaniwa', '伊佐爾波'),
    'A15': ('Shigemachi', '重町'),
    'A16': ('Asakayama', '浅香山'),
    'A17': ('Tatsumi', '巽'),
    'A18': ('Tanabe', '田辺'),
    'A19': ('Tobe Honmachi', '砥部本町'),
    'A20': ('Tobe Kaigan', '砥部海岸'),
    # Line B
    'B01': ('Kume Chuo', '久米中央'),
    'B02': ('Gotenyama', '御殿山'),
    'B03': ('Kume Gakuin-mae', '久米学院前'),
    'B04': ('Hanamaki Koen', '花巻公園'),
    'B05': ('Koga', '甲賀'),
    'B06': ('Tedori Chuo', '手取中央'),
    'B07': ('Kita Tedori', '北手取'),
    'B08': ('Saki', '左記'),
    'B09': ('Hamagawa', '濱川'),
    'B10': ('National Stadium', '国立競技場'),
    'B11': ('Hino', 'ひの'),
    'B12': ('Kasuganohara', '春日ノ原'),
    'B13': ('Tokachi', '十勝'),
    'B14': ('Kinoshita Park', '木下公園'),
    'B15': ('Otemachi', '大手町'),
    'B16': ('Naiki Mon', '内記門'),
    'B17': ('Aoyama Yagura', '青山櫓'),
    'B18': ('Aoyama', '青山'),
    'B19': ('Nanboku Nagashima', '南北長島'),
    'B20': ('Suminoe', '住之江'),
    'B21': ('Chikanada', '千賀灘'),
    'B22': ('Tokushige', '徳重'),
    'B23': ('Kasumi', '霞'),
    'B24': ('Kitanada', 'きたなだ'),
    # Line C
    'C01': ('Okami Chuo', '大紙中央'),
    # Line I
    'I01': ('National Diet of Okaiken', '国会議事堂前'),
    'I02': ('Otemachi', '大手町'),
    'I03': ('Kawabata Mon', '川端門'),
    'I04': ('Nishidori', '西通'),
    # Line K
    'K01': ('Tokai', '遠海'),
    'K02': ('Makoya', '眞子屋'),
    'K03': ('Mitani', '三谷'),
    'K04': ('Teruo', '輝夫'),
    'K05': ('Hagoromo', '羽衣'),
    'K06': ('Hanazono', '花園'),
    'K07': ('Yamabe', '山邉'),
    'K08': ('Sakuradori', 'さくらどおり'),
    'K09': ('Imamura', '今村'),
    'K10': ('Hamakura', '濱倉'),
    'K11': ('Tashiro', '田代'),
    'K12': ('Suminoe', '住之江'),
    'K13': ('Yugawara', '湯河原'),
    'K14': ('Tamade', '玉出'),
    'K15': ('Yuki University', '由紀大学前'),
    'K16': ('Uramachi', '裏町'),
    # Line M
    'M01': ('Yuyama Chuo', '友山中央'),
    'M02': ('Higashi-Yuyama', '東友山'),
    'M03': ('Nishi-Sugisawa', '西杉沢'),
    'M04': ('Hon-Sugisawa', '本杉沢'),
    'M05': ('Sakura', '佐倉'),
    'M06': ('Iwaida', '岩井田'),
    'M07': ('Kanda Park', '神田公園'),
    'M08': ('Kandacho', '神田町'),
    'M09': ('Tatara', '多々良'),
    'M10': ('Mizusawa', '水沢'),
    'M11': ('Kawabata-kyo', '川端京'),
    'M12': ('Misake', '味酒'),
    'M13': ('Nishi-Kamiya', '西紙屋'),
    'M14': ('Kamiya-cho', '紙屋町'),
    'M15': ('Hozumi-Oiwake', '穂積追分'),
    'M16': ('Sakaemachi', '栄町'),
    'M17': ('Aoi (Gakushuin-mae)', '葵 (学習院前)'),
    'M18': ('Tsubaki', '椿'),
    'M19': ('Otemachi', '大手町'),
    'M20': ('Okami Chuo', '大紙中央'),
    'M21': ('Mugishima', '麦島'),
    'M22': ('Miyoshi-Nagashima', '三好長島'),
    'M23': ('Motomachi', '本町'),
    'M24': ('Honmyoji', '本妙寺'),
    'M25': ('Taisho', '大正'),
    'M26': ('Tama Center', '多摩センター'),
    'M27': ('Sozenji', '崇禅寺'),
    'M28': ('Tamade', '玉出'),
    'M29': ('Tokuyama Hondori', '徳山本通'),
    'M30': ('Rokumanji', '六万寺'),
    'M31': ('Fukaebashi', '深江橋'),
    'M32': ('Komyoike', '光明池'),
    'M33': ('Tsukimiyama', '月見山'),
    'M34': ('Otori', '鳳'),
    'M35': ('Iyonada', '伊予灘'),
    'M36': ('Nanko-guchi', '南港口'),
    'M37': ('Takasago', '高砂'),
    'M38': ('Tobe Kaigan', '砥部海岸'),
    'M39': ('Koizumi', '古泉'),
    'M40': ('Nishi-Masaki', '西松前'),
    'M41': ('Masaki', '松前'),
    'M42': ('Okada', '岡田'),
    # Line S
    'S01': ('Nakamizu', '中瑞'),
    'S02': ('Imaichi-Meimon', '今市名門'),
    'S03': ('Konishi', '小西'),
    'S04': ('Okami Chuo', '大紙中央'),
    # Line T
    'T01': ('Tedori Chuo', '手取中央'),
    'T02': ('Tedori Hasaki', '手取羽崎'),
    'T03': ('Matsubara-Senri', '松原千里'),
    'T04': ('Minami Oka', '南岡'),
    'T05': ('Oka Bancho', '岡番町'),
    'T06': ('Kanaya', '金屋'),
    'T07': ('Futaguchi', '蓋口'),
    'T08': ('Ibigawa', '揖斐川'),
    'T09': ('Nishi Uonuma', '西魚沼'),
    'T10': ('Kajiya Machi', '鍛冶屋町'),
    'T11': ('Kawabata-kyo', '川端京'),
    'T12': ('Akitetsu-Tokai', '秋鉄遠海'),
    'T13': ('Hokuei', '北栄'),
    'T14': ('Tedori Meimon', '手取名門'),
    'T15': ('Sanno', '山王'),
    'T16': ('Higashi Sanno', '東山王'),
    'T17': ('Hinode', '日之出'),
    'T18': ('Motojima', '本島'),
    'T19': ('Sakuradori', 'さくらどおり'),
    'T20': ('Aoyama', '青山'),
    'T21': ('City Hall', '市役所前'),
    'T22': ('Nagashima Park', '長島公園'),
    'T23': ('Shiba Park', '芝公園'),
    'T24': ('Tama Center', '多摩センター'),
    'T25': ('Uwagome', '宇和米'),
    'T26': ('Bandaimachi', '磐梯町'),
    'T27': ('Takagawa', '高川'),
    'T28': ('Minami Isaniwa', '南伊佐爾波'),
    'T29': ('Minami Okami', '南大紙'),
    'T30': ('Harado', '原戸'),
    'T31': ('Hashida', '橋田'),
    'T32': ('Kawagiri', '川桐'),
    'T33': ('Ozai', '大在'),
    'T34': ('Tobe Museum', '砥部博物館前'),
    # Line Z
    'Z01': ('Omoteyama', '俵山'),
    'Z02': ('Ishioka', '石岡'),
    'Z03': ('Otsuki', '大月'),
    'Z04': ('Higashi Takanoko', '東高野子'),
    'Z05': ('Sakuragi', '桜木'),
    'Z06': ('Yokogahara', '横ヶ原'),
    'Z07': ('Takanohara', '高ノ原'),
    'Z08': ('Kosaki', '小咲'),
    'Z09': ('Akano', '赤野'),
    'Z10': ('Nishi Kashiwa', '西柏'),
    'Z11': ('Kashiwa Honmachi', '柏本町'),
    'Z12': ('Takenotsuka', '竹ノ塚'),
    'Z13': ('Hanami', '花見'),
    'Z14': ('Matsuno', '松野'),
    'Z15': ('Mikura', '末蔵'),
    'Z16': ('Okaichi', '岡市'),
    'Z17': ('Nishioka', '西岡'),
    'Z18': ('Nishi Kanaya', '西金屋'),
    'Z19': ('Futaguchi', '蓋口'),
    'Z20': ('Minami Uonuma', '南魚沼'),
    'Z21': ('Uonumacho', '魚沼町'),
    'Z22': ('Hon-Uonuma', '本魚沼'),
    'Z23': ('Uonuma Sanchome', '魚沼三丁目'),
    'Z24': ('Minami Misake', '南味酒'),
    'Z25': ('Kamiya Gochome', '紙屋五丁目'),
    'Z26': ('Kamiya-cho', '紙屋町'),
    'Z27': ('Hozumi-Oiwake', '穂積追分'),
    'Z28': ('Matsubaraguchi', '松原口'),
    'Z29': ('Matsubayashi', '松林'),
    'Z30': ('Kasuga', '春日'),
    'Z31': ('Kasuganohara', '春日ノ原'),
    'Z32': ('Itobashi', '糸橋'),
    'Z33': ('Kayabashi', '萱橋'),
    'Z34': ('Minami Nagashima (Spa World Mae)', '南長島 (スパーワルド前)'),
    'Z35': ('Kusanaga', '草永'),
    'Z36': ('Omi', '近江'),
    'Z37': ('Shiraishi', '白石'),
    'Z38': ('Tomita', '富田'),
    'Z39': ('Kawasaki', '川崎'),
    'Z40': ('Ikuno', '生野'),
    'Z41': ('Bandaimachi', '磐梯町'),
    'Z42': ('Uramachi', '裏町'),
    'Z43': ('Yogo', '余郷'),
    'Z44': ('Hatano', '羽田野'),
    'Z45': ('Tokuyama Hondori', '徳山本通'),
    'Z46': ('Rokumanji', '六万寺'),
    'Z47': ('Fukaebashi', '深江橋'),
    'Z48': ('Sugimoto', '杉本'),
    'Z49': ('Minami Otori', '南鳳'),
    'Z50': ('Atsuta', '熱田'),
    'Z51': ('Tatsumi', '巽'),
    'Z52': ('Higashi Shigemachi', '東重町'),
    'Z53': ('Minami Okami', '南大紙'),
    'Z54': ('Tobeguchi', '砥部口'),
    'Z55': ('Satomura', '里村'),
    'Z56': ('Sekiya', '関谷'),
    'Z57': ('Amano', '天野'),
    'Z58': ('Yatomura', '谷戸村'),
    'Z59': ('Kawaei', '川栄'),
    'Z60': ('Hojo Daigaku-mae', '北条大学前'),
    # Airport stations
    'R01': ('Okami-Tobu Airport (Terminal 1)', '岡見東部空港（第1ターミナル）'),
}

# Also restore airport T2
airport_t2_names = ('Okami-Tobu Airport (Terminal 2)', '岡見東部空港（第2ターミナル）')

restored = 0
for idx, row in stations.iterrows():
    sid = str(row.get('station_id', '')).strip()
    name_en = str(row.get('name_en', ''))
    
    # Check if this is an original station that needs restoring
    if sid in original_names:
        orig_en, orig_jp = original_names[sid]
        if name_en != orig_en:
            print(f"  RESTORE: {sid} {name_en} -> {orig_en}")
            stations.at[idx, 'name_en'] = orig_en
            stations.at[idx, 'name_jp'] = orig_jp
            restored += 1
    
    # Restore airport T2
    if 'Terminal 2' in name_en or (sid.startswith('I') and 'Airport' in str(row.get('name_en', ''))):
        if name_en != airport_t2_names[0]:
            print(f"  RESTORE: {sid} {name_en} -> {airport_t2_names[0]}")
            stations.at[idx, 'name_en'] = airport_t2_names[0]
            stations.at[idx, 'name_jp'] = airport_t2_names[1]
            restored += 1

# Also restore any station with "Airport" in the name
for idx, row in stations.iterrows():
    name_en = str(row.get('name_en', ''))
    if 'Airport' in name_en and 'Okami-Tobu' not in name_en:
        sid = str(row.get('station_id', ''))
        if 'Terminal 1' in str(row.get('name_en', '')) or sid == 'R01':
            stations.at[idx, 'name_en'] = 'Okami-Tobu Airport (Terminal 1)'
            stations.at[idx, 'name_jp'] = '岡見東部空港（第1ターミナル）'
            print(f"  RESTORE AIRPORT: {sid}")
            restored += 1
        elif 'Terminal 2' in str(row.get('name_en', '')) or 'I12' in sid or 'I13' in sid:
            stations.at[idx, 'name_en'] = 'Okami-Tobu Airport (Terminal 2)'
            stations.at[idx, 'name_jp'] = '岡見東部空港（第2ターミナル）'
            print(f"  RESTORE AIRPORT: {sid}")
            restored += 1

print(f"\nRestored {restored} original station names")

# Now check for terminus stations on all lines
print("\n=== TERMINUS CHECK ===")
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
lines = gpd.read_file(lines_path)

from shapely.ops import nearest_points

for _, line_row in lines.iterrows():
    lc = str(line_row['letter code']).strip()
    line_geom = line_row.geometry
    line_start = Point(line_geom.coords[0])
    line_end = Point(line_geom.coords[-1])
    
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    if len(line_st) == 0:
        print(f"  {lc}: NO STATIONS")
        continue
    
    first_st = line_st.iloc[0]
    last_st = line_st.iloc[-1]
    
    d_start = first_st.geometry.distance(line_start)
    d_end = last_st.geometry.distance(line_end)
    
    # If the first/last station is more than ~500m from the line endpoint, no terminus
    if d_start > 0.005:
        print(f"  {lc}: MISSING START TERMINUS (first station {first_st['name_en']} is {d_start*111000:.0f}m from line start)")
    if d_end > 0.005:
        print(f"  {lc}: MISSING END TERMINUS (last station {last_st['name_en']} is {d_end*111000:.0f}m from line end)")

stations.to_file(path, driver='GPKG')
print(f"\nSaved {len(stations)} stations")
