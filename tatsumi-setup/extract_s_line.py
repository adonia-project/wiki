import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Extract just S line stations
s_stations = [s for s in data if s.get('line_code') == 'S' and s.get('system') == 'Metro']
s_stations.sort(key=lambda x: x['sequence'])

# Also extract all other Metro stations for transfer matching
other_metro = [s for s in data if s.get('line_code') != 'S' and s.get('system') == 'Metro']

# Extract OR and Private stations
or_stations = [s for s in data if s.get('system') == 'OR']
priv_stations = [s for s in data if s.get('system') == 'Private']

# Find transfers by coordinate matching (0.003° threshold)
transfers = {}
for s_station in s_stations:
    s_lat = s_station.get('lat')
    s_lon = s_station.get('lon')
    if s_lat is None or s_lon is None:
        continue
    s_seq = int(s_station['sequence'])
    s_name = s_station['name_en'].replace(' (S)', '').strip()
    
    transfers[s_seq] = []
    
    # Check other Metro stations
    for m_station in other_metro:
        m_lat = m_station.get('lat')
        m_lon = m_station.get('lon')
        if m_lat is None or m_lon is None:
            continue
        if abs(s_lat - m_lat) < 0.003 and abs(s_lon - m_lon) < 0.003:
            m_code = m_station['line_code']
            m_seq = int(m_station['sequence'])
            m_name = m_station['name_en'].replace(f' ({m_code})', '').strip()
            # Only match if same name OR very close (within 0.001)
            if m_name == s_name or (abs(s_lat - m_lat) < 0.001 and abs(s_lon - m_lon) < 0.001):
                transfers[s_seq].append({
                    'type': 'metro',
                    'code': m_code,
                    'seq': m_seq,
                    'name': m_name
                })
    
    # Check OR stations
    for o_station in or_stations:
        o_lat = o_station.get('lat')
        o_lon = o_station.get('lon')
        if o_lat is None or o_lon is None:
            continue
        if abs(s_lat - o_lat) < 0.003 and abs(s_lon - o_lon) < 0.003:
            o_name = o_station.get('name_en', '')
            o_line = o_station.get('line_name', '')
            # Check hub_info too
            hub_info = o_station.get('hub_info', '')
            if s_name in hub_info or o_name == s_name or (abs(s_lat - o_lat) < 0.001 and abs(s_lon - o_lon) < 0.001):
                transfers[s_seq].append({
                    'type': 'or',
                    'line': o_line,
                    'name': o_name
                })
    
    # Check Private stations
    for p_station in priv_stations:
        p_lat = p_station.get('lat')
        p_lon = p_station.get('lon')
        if p_lat is None or p_lon is None:
            continue
        if abs(s_lat - p_lat) < 0.003 and abs(s_lon - p_lon) < 0.003:
            p_name = p_station.get('name_en', '')
            p_line = p_station.get('line_name', '')
            hub_info = p_station.get('hub_info', '')
            if s_name in hub_info or p_name == s_name or (abs(s_lat - p_lat) < 0.001 and abs(s_lon - p_lon) < 0.001):
                transfers[s_seq].append({
                    'type': 'private',
                    'line': p_line,
                    'name': p_name
                })

# Deduplicate transfers by line
for seq in transfers:
    seen = set()
    deduped = []
    for t in transfers[seq]:
        if t['type'] == 'metro':
            key = f"metro_{t['code']}_{t['seq']}"
        else:
            key = f"{t['type']}_{t.get('line', '')}"
        if key not in seen:
            seen.add(key)
            deduped.append(t)
    transfers[seq] = deduped

# Save subset
output = {
    'stations': s_stations,
    'transfers': {str(k): v for k, v in transfers.items()}
}

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\s_line_subset.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Saved {len(s_stations)} S line stations with {sum(len(v) for v in transfers.values())} transfers")
for seq in sorted(transfers.keys()):
    if transfers[seq]:
        print(f"  S{seq:02d}: {transfers[seq]}")
