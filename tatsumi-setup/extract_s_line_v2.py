import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

metro = data['metro']
or_data = data['or']
priv_data = data['private']

# S line stations
s_stations = metro['S']
s_stations.sort(key=lambda x: x['sequence'])

# All other Metro stations for transfer matching
other_metro = []
for code, stations in metro.items():
    if code != 'S':
        for s in stations:
            s['line_code'] = code
            other_metro.append(s)

# OR stations
or_stations = []
for line_name, stations in or_data.items():
    for s in stations:
        s['line_name'] = line_name
        or_stations.append(s)

# Private stations
priv_stations = []
for line_name, stations in priv_data.items():
    for s in stations:
        s['line_name'] = line_name
        priv_stations.append(s)

# Metro line code -> wiki title mapping
metro_wiki = {
    'A': ('Asahi Line', 'Asahi Line'),
    'B': ('Nanboku Line', 'Nanboku Line'),
    'C': ('Chūō Line', 'Chūō Line (Okami)'),
    'D': ('Tedorigawa Line', 'Tedorigawa Line'),
    'G': ('Tokushige Line', 'Tokushige Line'),
    'H': ('Hitotsubashi Line', 'Hitotsubashi Line'),
    'I': ('Imaichi Line', 'Imaichi Line'),
    'K': ('Tokuyama Line', 'Tokuyama Line'),
    'M': ('Miyoshi Line', 'Miyoshi Line'),
    'N': ('Nagata Line', 'Nagata Line'),
    'P': ('Nankō Port Town Line', 'Nankō Port Town Line'),
    'T': ('Tozai Line', 'Tozai Line (Okami)'),
}

# OR line name -> wiki title
or_wiki = {
    'OR Main Line': 'OR Main Line',
    'OR Okami Loop Line': 'OR Okami Loop Line',
    'OR Fukushima Line': 'OR Fukushima Line',
    'OR Iwashi Line': 'OR Iwashi Line',
    'OR Iyo Line': 'OR Iyo Line',
    'OR Okazaki Line': 'OR Okazaki Line',
    'OR Yamagata Line': 'OR Yamagata Line',
    'OR Ishite Line': 'OR Ishite Line',
    'OR Kurose Line': 'OR Kurose Line',
    'OR Minato Line': 'OR Minato Line',
    'OR Nishi-Harujima Main Line': 'OR Nishi-Harujima Main Line',
    'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)': 'OR Nishi-Harujima Main Line (Fukushima-Shinagawa)',
    'OR Okami-Tobu Line': 'OR Okami-Tobu Line',
    'OR Raisakura Line': 'OR Raisakura Line',
    'OR Hazu Line': 'OR Hazu Line',
}

# Private line name -> wiki title
priv_wiki = {
    'Akitetsu Akita Line': 'Akitetsu Akita Line',
    'Akitetsu Naraha Line': 'Akitetsu Naraha Line',
    'Akitetsu Yunohara Line': 'Akitetsu Yunohara Line',
    'Akitetsu Asahi Line Connector': 'Akitetsu Asahi Line Connector',
    'Fukukyu Fukushima Line': 'Fukukyu Fukushima Line',
    'Fukukyu Tomioka Line': 'Fukukyu Tomioka Line',
    'Fukuden Fukushima Airport Line': 'Fukuden Fukushima Airport Line',
    'Okaden Toyohama Line': 'Okaden Toyohama Line',
    'Okaden Okazaki Line': 'Okaden Okazaki Line',
    'Sanshi Main Line': 'Sanshi Main Line',
    'Sanshi Mikami Line': 'Sanshi Mikami Line',
    'Sugitetsu Main Line': 'Sugitetsu Main Line',
    'Tokuden Main Line': 'Tokuden Main Line',
    'Tokuden Sakae Line': 'Tokuden Sakae Line',
    'Tokuden Airport Express Line': 'Tokuden Airport Express Line',
    'Toukai Main Line': 'Toukai Main Line',
    'Yometsu Main Line': 'Yometsu Main Line',
    'Yometetsu Hijikawa Line': 'Yometetsu Hijikawa Line',
    'Matsubara Electric Railway': 'Matsubara Electric Railway',
    'Matsubara Electric Railway Senri Line': 'Matsubara Electric Railway Senri Line',
    'Gomyo Railway Dogo Line': 'Gomyo Railway Dogo Line',
    'Gomyo Railway Gomyo Line': 'Gomyo Railway Gomyo Line',
}

# Find transfers
transfers = {}
for s_station in s_stations:
    s_lat = s_station.get('lat')
    s_lon = s_station.get('lon')
    s_seq = s_station['sequence']
    s_name = s_station['name_en'].replace(' (S)', '').strip()
    
    transfers[s_seq] = []
    
    # Metro transfers
    for m_station in other_metro:
        m_lat = m_station.get('lat')
        m_lon = m_station.get('lon')
        if m_lat is None or m_lon is None:
            continue
        if abs(s_lat - m_lat) < 0.003 and abs(s_lon - m_lon) < 0.003:
            m_code = m_station['line_code']
            m_seq = m_station['sequence']
            m_name = m_station['name_en'].replace(f' ({m_code})', '').strip()
            if m_name == s_name or (abs(s_lat - m_lat) < 0.001 and abs(s_lon - m_lon) < 0.001):
                display, wiki = metro_wiki.get(m_code, (m_code, m_code))
                transfers[s_seq].append(f"{{{{OMSN|{m_code}|{m_seq:02d}}}}} [[{wiki}|{display}]]")
    
    # OR transfers
    seen_or = set()
    for o_station in or_stations:
        o_lat = o_station.get('lat')
        o_lon = o_station.get('lon')
        if o_lat is None or o_lon is None:
            continue
        if abs(s_lat - o_lat) < 0.003 and abs(s_lon - o_lon) < 0.003:
            o_name = o_station.get('name_en', '')
            o_line = o_station.get('line_name', '')
            hub_info = o_station.get('hub_info', '')
            if s_name in (hub_info or '') or o_name == s_name or (abs(s_lat - o_lat) < 0.001 and abs(s_lon - o_lon) < 0.001):
                wiki = or_wiki.get(o_line, o_line)
                if wiki not in seen_or:
                    seen_or.add(wiki)
                    transfers[s_seq].append(f"[[{wiki}]]")
    
    # Private transfers
    seen_priv = set()
    for p_station in priv_stations:
        p_lat = p_station.get('lat')
        p_lon = p_station.get('lon')
        if p_lat is None or p_lon is None:
            continue
        if abs(s_lat - p_lat) < 0.003 and abs(s_lon - p_lon) < 0.003:
            p_name = p_station.get('name_en', '')
            p_line = p_station.get('line_name', '')
            hub_info = p_station.get('hub_info', '')
            if s_name in (hub_info or '') or p_name == s_name or (abs(s_lat - p_lat) < 0.001 and abs(s_lon - p_lon) < 0.001):
                wiki = priv_wiki.get(p_line, p_line)
                if wiki not in seen_priv:
                    seen_priv.add(wiki)
                    transfers[s_seq].append(f"[[{wiki}]]")

# Build station table data
table_data = []
for s in s_stations:
    seq = s['sequence']
    name = s['name_en'].replace(' (S)', '').strip()
    kanji = s.get('name_jp', '')
    ward = s.get('ward', '')
    if ward:
        location = f"{ward}-ku, Okami"
    else:
        location = "Okami"
    transfer_str = '<br>'.join(transfers.get(seq, []))
    table_data.append({
        'seq': seq,
        'name': name,
        'kanji': kanji,
        'location': location,
        'transfers': transfer_str
    })

# Save as JSON
output = {'stations': table_data}
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\s_line_subset.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"Saved {len(table_data)} S line stations")
for s in table_data:
    t = f" -> {s['transfers']}" if s['transfers'] else ""
    print(f"  S{s['seq']:02d} {s['name']:<30s} | {s['kanji']:<10s} | {s['location']}{t}")
