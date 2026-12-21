import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Collect all stations
all_stations = []
for line_code, stations in data['metro'].items():
    for s in stations:
        s['system'] = 'Metro'
        s['line_code'] = line_code
        all_stations.append(s)
for line_name, line_data in data['or'].items():
    for s in line_data['stations']:
        s['system'] = 'OR'
        s['line_name'] = line_name
        all_stations.append(s)
for line_name, line_data in data['private'].items():
    for s in line_data['stations']:
        s['system'] = 'Private'
        s['line_name'] = line_name
        all_stations.append(s)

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

# Process each remaining line
for target_code in ['S', 'G', 'K', 'P', 'T']:
    target_stations = [s for s in all_stations if s.get('system') == 'Metro' and s.get('line_code') == target_code]
    target_stations.sort(key=lambda x: x['sequence'])

    transfers = {}
    for s_station in target_stations:
        s_lat = s_station.get('lat')
        s_lon = s_station.get('lon')
        s_seq = int(s_station['sequence'])
        s_name = s_station['name_en'].replace(f' ({target_code})', '').strip()

        transfers[s_seq] = []
        for other in all_stations:
            if other is s_station:
                continue
            if other.get('system') == 'Metro' and other.get('line_code') == target_code:
                continue
            o_lat = other.get('lat')
            o_lon = other.get('lon')
            if o_lat is None or o_lon is None:
                continue
            if abs(s_lat - o_lat) < 0.003 and abs(s_lon - o_lon) < 0.003:
                o_name = other.get('name_en', '').strip()
                hub_info = other.get('hub_info') or ''
                if o_name == s_name or (abs(s_lat - o_lat) < 0.001 and abs(s_lon - o_lon) < 0.001) or s_name in hub_info:
                    if other['system'] == 'Metro':
                        transfers[s_seq].append({
                            'type': 'metro', 'code': other['line_code'],
                            'seq': int(other['sequence']),
                            'wiki_title': metro_names.get(other['line_code'], ''),
                            'display': metro_display.get(other['line_code'], '')
                        })
                    elif other['system'] == 'OR':
                        transfers[s_seq].append({'type': 'or', 'wiki': other.get('line_name', '')})
                    elif other['system'] == 'Private':
                        transfers[s_seq].append({'type': 'private', 'wiki': other.get('line_name', '')})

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

    output = {
        'stations': [{'code': s['code'], 'name_en': s['name_en'].replace(f' ({target_code})', '').strip(),
                       'name_jp': s.get('name_jp', ''), 'sequence': s['sequence'],
                       'ward': s.get('ward', '')} for s in target_stations],
        'transfers': {str(k): v for k, v in transfers.items()}
    }

    path = rf'B:\02_GIT CONNECTED\wiki\tatsumi-setup\{target_code.lower()}_line_subset.json'
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    n_transfers = sum(len(v) for v in transfers.values())
    print(f"{target_code}: {len(target_stations)} stations, {n_transfers} transfers")
    for seq in sorted(transfers.keys()):
        if transfers[seq]:
            print(f"  {target_code}{seq:02d}: {[(t.get('display', t.get('wiki', ''))) for t in transfers[seq]]}")
