import json, sys, math
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Collect all stations across all systems
all_stations = []

# Metro
for line_code, stations in data['metro'].items():
    for s in stations:
        s['system'] = 'Metro'
        s['line_code'] = line_code
        all_stations.append(s)

# OR
for line_name, line_data in data['or'].items():
    for s in line_data['stations']:
        s['system'] = 'OR'
        s['line_name'] = line_name
        all_stations.append(s)

# Private
for line_name, line_data in data['private'].items():
    for s in line_data['stations']:
        s['system'] = 'Private'
        s['line_name'] = line_name
        all_stations.append(s)

# S line stations
s_stations = [s for s in all_stations if s.get('system') == 'Metro' and s.get('line_code') == 'S']
s_stations.sort(key=lambda x: x['sequence'])

# Find transfers
metro_names = {
    'A': 'Asahi Line', 'B': 'Nanboku Line', 'C': 'Chūō Line (Okami)', 'D': 'Tedorigawa Line',
    'G': 'Tokushige Line', 'H': 'Hitotsubashi Line', 'I': 'Imaichi Line',
    'K': 'Tokuyama Line', 'M': 'Miyoshi Line', 'N': 'Nagata Line',
    'P': 'Nankō Port Town Line', 'S': 'Shitayanagi Line', 'T': 'Tozai Line (Okami)'
}

metro_display = {
    'A': 'Asahi Line', 'B': 'Nanboku Line', 'C': 'Chūō Line', 'D': 'Tedorigawa Line',
    'G': 'Tokushige Line', 'H': 'Hitotsubashi Line', 'I': 'Imaichi Line',
    'K': 'Tokuyama Line', 'M': 'Miyoshi Line', 'N': 'Nagata Line',
    'P': 'Nankō Port Town Line', 'S': 'Shitayanagi Line', 'T': 'Tozai Line'
}

or_names = {
    'OR Main Line': 'OR Main Line', 'OR Okami Loop Line': 'OR Okami Loop Line',
    'OR Fukushima Line': 'OR Fukushima Line', 'OR Iwashi Line': 'OR Iwashi Line',
    'OR Iyo Line': 'OR Iyo Line', 'OR Okazaki Line': 'OR Okazaki Line',
    'OR Yamagata Line': 'OR Yamagata Line', 'OR Ishite Line': 'OR Ishite Line',
    'OR Kurose Line': 'OR Kurose Line', 'OR Minato Line': 'OR Minato Line',
    'OR Nishi-Harujima Main Line': 'OR Nishi-Harujima Main Line',
    'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)': 'OR Nishi-Harujima Main Line (Fukushima-Shinagawa)',
    'OR Okami-Tobu Line': 'OR Okami-Tobu Line', 'OR Raisakura Line': 'OR Raisakura Line',
    'OR Hazu Line': 'OR Hazu Line',
}

priv_names = {
    'Akitetsu Akita Line': 'Akitetsu Akita Line', 'Akitetsu Naraha Line': 'Akitetsu Naraha Line',
    'Akitetsu Yunohara Line': 'Akitetsu Yunohara Line', 'Fukukyu Fukushima Line': 'Fukukyu Fukushima Line',
    'Fukukyu Tomioka Line': 'Fukukyu Tomioka Line', 'Okaden Toyohama Line': 'Okaden Toyohama Line',
    'Okaden Okazaki Line': 'Okaden Okazaki Line', 'Sanshi Main Line': 'Sanshi Main Line',
    'Tokuden Main Line': 'Tokuden Main Line', 'Toukai Main Line': 'Toukai Main Line',
    'Yometsu Main Line': 'Yometsu Main Line', 'Matsubara Electric Railway': 'Matsubara Electric Railway',
    'Matsubara Electric Railway Senri Line': 'Matsubara Electric Railway Senri Line',
    'Sugitetsu Main Line': 'Sugitetsu Main Line', 'Sanshi Mikami Line': 'Sanshi Mikami Line',
    'Tokuden Airport Express Line': 'Tokuden Airport Express Line',
    'Gomyo Railway Dogo Line': 'Gomyo Railway Dogo Line', 'Gomyo Railway Gomyo Line': 'Gomyo Railway Gomyo Line',
    'Yometetsu Hijikawa Line': 'Yometetsu Hijikawa Line', 'Tokuden Sakae Line': 'Tokuden Sakae Line',
}

transfers = {}
for s_station in s_stations:
    s_lat = s_station.get('lat')
    s_lon = s_station.get('lon')
    s_seq = int(s_station['sequence'])
    s_name = s_station['name_en'].replace(' (S)', '').strip()
    
    transfers[s_seq] = []
    
    for other in all_stations:
        if other is s_station:
            continue
        if other.get('system') == 'Metro' and other.get('line_code') == 'S':
            continue
        
        o_lat = other.get('lat')
        o_lon = other.get('lon')
        if o_lat is None or o_lon is None:
            continue
        
        if abs(s_lat - o_lat) < 0.003 and abs(s_lon - o_lon) < 0.003:
            o_name = other.get('name_en', '').strip()
            # Match by name or very close proximity
            hub_info = other.get('hub_info', '')
            if o_name == s_name or (abs(s_lat - o_lat) < 0.001 and abs(s_lon - o_lon) < 0.001) or s_name in hub_info:
                if other['system'] == 'Metro':
                    transfers[s_seq].append({
                        'type': 'metro',
                        'code': other['line_code'],
                        'seq': int(other['sequence']),
                        'wiki_title': metro_names.get(other['line_code'], other['line_code']),
                        'display': metro_display.get(other['line_code'], other['line_code'])
                    })
                elif other['system'] == 'OR':
                    line_name = other.get('line_name', '')
                    wiki_name = or_names.get(line_name, line_name)
                    transfers[s_seq].append({
                        'type': 'or',
                        'wiki': wiki_name
                    })
                elif other['system'] == 'Private':
                    line_name = other.get('line_name', '')
                    wiki_name = priv_names.get(line_name, line_name)
                    transfers[s_seq].append({
                        'type': 'private',
                        'wiki': wiki_name
                    })
    
    # Deduplicate
    seen = set()
    deduped = []
    for t in transfers[s_seq]:
        if t['type'] == 'metro':
            key = f"metro_{t['code']}_{t['seq']}"
        else:
            key = f"{t['type']}_{t.get('wiki', '')}"
        if key not in seen:
            seen.add(key)
            deduped.append(t)
    transfers[s_seq] = deduped

# Save subset
output = {
    'stations': [{'code': s['code'], 'name_en': s['name_en'].replace(' (S)', '').strip(), 'name_jp': s.get('name_jp', ''), 'sequence': s['sequence'], 'ward': s.get('ward', '')} for s in s_stations],
    'transfers': {str(k): v for k, v in transfers.items()}
}

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\s_line_subset.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Saved {len(s_stations)} S line stations with {sum(len(v) for v in transfers.values())} transfers")
for seq in sorted(transfers.keys()):
    if transfers[seq]:
        print(f"  S{seq:02d}: {transfers[seq]}")
