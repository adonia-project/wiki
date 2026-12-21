import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Metro line wiki titles
metro_wiki = {
    'A': 'Asahi Line',
    'B': 'Nanboku Line (Okami)',
    'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line',
    'G': 'Tokushige Line',
    'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line',
    'K': 'Tokuyama Line (Okami Metro)',
    'M': 'Miyoshi Line',
    'N': 'Nagata Line',
    'P': 'Nankō Port Town Line',
    'S': 'Shitayanagi Line',
    'T': 'Tozai Line (Okami)',
}

# OR line name mappings (from the task description)
# O=Main, L=Loop, F=Fukushima, W=Iwashi, Y=Iyo, Q=Okazaki, J=Yamagata, E=Ishite, U=Kurose, V=Minato, R=Nishi-Harujima, X=Nishi-Harujima(Fukushima-Shinagawa), Z=Okami-Tobu, B=Raisakura, D=Hazu
or_code_to_name = {
    'O': 'Main Line',
    'L': 'Loop Line',
    'F': 'Fukushima Line',
    'W': 'Iwashi Line',
    'Y': 'Iyo Line',
    'Q': 'Okazaki Line',
    'J': 'Yamagata Line',
    'E': 'Ishite Line',
    'U': 'Kurose Line',
    'V': 'Minato Line',
    'R': 'Nishi-Harujima Line',
    'X': 'Nishi-Harujima Line',
    'Z': 'Okami-Tobu Line',
    'B': 'Raisakura Line',
    'D': 'Hazu Line',
}

# Private line code mappings
# AK=Akitetsu Akita Line, AN=Akitetsu Naraha Line, AY=Akitetsu Yunohara Line, FK=Fukukyu Fukushima Line, FT=Fukukyu Tomioka Line, OT=Okaden Toyohama Line, OO=Okaden Okazaki Line, SM=Sanshi Main Line, TM=Tokuden Main Line, TK=Toukai Main Line, YM=Yometsu Main Line, ME=Matsubara Electric Railway, MS=Matsubara Electric Railway Senri Line, SG=Sugitetsu Main Line, SK=Sanshi Mikami Line, TX=Tokuden Airport Express Line, GD=Gomyo Railway Dogo Line, GG=Gomyo Railway Gomyo Line, YH=Yometetsu Hijikawa Line, TS=Tokuden Sakae Line
private_code_to_name = {
    'AK': 'Akitetsu Akita Line',
    'AN': 'Akitetsu Naraha Line',
    'AY': 'Akitetsu Yunohara Line',
    'FK': 'Fukukyu Fukushima Line',
    'FT': 'Fukukyu Tomioka Line',
    'OT': 'Okaden Toyohama Line',
    'OO': 'Okaden Okazaki Line',
    'SM': 'Sanshi Main Line',
    'TM': 'Tokuden Main Line',
    'TK': 'Toukai Main Line',
    'YM': 'Yometsu Main Line',
    'ME': 'Matsubara Electric Railway',
    'MS': 'Matsubara Electric Railway Senri Line',
    'SG': 'Sugitetsu Main Line',
    'SK': 'Sanshi Mikami Line',
    'TX': 'Tokuden Airport Express Line',
    'GD': 'Gomyo Railway Dogo Line',
    'GG': 'Gomyo Railway Gomyo Line',
    'YH': 'Yometetsu Hijikawa Line',
    'TS': 'Tokuden Sakae Line',
}

# Collect all stations
all_stations = []

# Metro
for line_code, stations in data['metro'].items():
    for st in stations:
        all_stations.append({
            'category': 'metro',
            'line_code': line_code,
            'line_name': metro_wiki.get(line_code, f'Unknown {line_code}'),
            'code': st['code'],
            'name_en': st['name_en'],
            'lat': st['lat'],
            'lon': st['lon'],
            'ward': st.get('ward', ''),
        })

# OR
for line_name, line_data in data['or'].items():
    line_code = line_data.get('code', '')
    display_name = or_code_to_name.get(line_code, line_name)
    for st in line_data.get('stations', []):
        all_stations.append({
            'category': 'or',
            'line_code': line_code,
            'line_name': display_name,
            'code': st.get('code', ''),
            'name_en': st.get('name_en', ''),
            'lat': st.get('lat', 0),
            'lon': st.get('lon', 0),
            'ward': st.get('ward', ''),
        })

# Private
for line_name, line_data in data['private'].items():
    line_code = line_data.get('code', '')
    display_name = private_code_to_name.get(line_code, line_name)
    for st in line_data.get('stations', []):
        all_stations.append({
            'category': 'private',
            'line_code': line_code,
            'line_name': display_name,
            'code': st.get('code', ''),
            'name_en': st.get('name_en', ''),
            'lat': st.get('lat', 0),
            'lon': st.get('lon', 0),
            'ward': st.get('ward', ''),
        })

# S line stations
s_stations = data['metro']['S']

# For each S station, find nearby stations
tolerance = 0.003
for s_st in s_stations:
    matches = []
    for other in all_stations:
        if other['category'] == 'metro' and other['line_code'] == 'S':
            continue
        if abs(other['lat'] - s_st['lat']) < tolerance and abs(other['lon'] - s_st['lon']) < tolerance:
            matches.append(other)

    if matches:
        print(f"\nS{s_st['code'][1:]} {s_st['name_en']} ({s_st['lat']}, {s_st['lon']}):")
        for m in matches:
            print(f"  [{m['category']}] {m['line_code']} | {m['code']} | {m['name_en']} | {m['line_name']} | lat={m['lat']}, lon={m['lon']}")
