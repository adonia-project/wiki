import geopandas as gpd
import sys, os, re, requests, json
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

# Read GIS data
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path, layer='Pkami Metro')

line_articles = {
    'M': 'Miyoshi Line', 'T': 'Tozai Line (Okami)', 'A': 'Asahi Line',
    'C': 'Chūō Line (Okami)', 'B': 'Nanboku Line (Okami)',
    'K': 'Tokuyama Line (Okami Metro)', 'N': 'Nagata Line',
    'I': 'Imaichi Line', 'S': 'Shitayanagi Line', 'D': 'Tedorigawa Line',
    'H': 'Hitotsubashi Line', 'G': 'Tokushige Line', 'P': 'Nankō Port Town Line',
}

line_files = {
    'M': 'Miyoshi Line.mediawiki', 'T': 'Tozai Line (Okami).mediawiki',
    'A': 'Asahi Line.mediawiki', 'C': 'Chūō Line (Okami).mediawiki',
    'B': 'Nanboku Line (Okami).mediawiki', 'K': 'Tokuyama Line (Okami Metro).mediawiki',
    'N': 'Nagata Line.mediawiki', 'I': 'Imaichi Line.mediawiki',
    'S': 'Shitayanagi Line.mediawiki', 'D': 'Tedorigawa Line.mediawiki',
    'H': 'Hitotsubashi Line.mediawiki', 'G': 'Tokushige Line.mediawiki',
    'P': 'Nankō Port Town Line.mediawiki',
}

# Build interchange lookup
print("Building interchange lookup...")
interchanges = defaultdict(list)
station_list = []
for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    station_list.append((lc, seq, name, ward, row.geometry))

for i, (lc1, seq1, name1, ward1, pt1) in enumerate(station_list):
    for j, (lc2, seq2, name2, ward2, pt2) in enumerate(station_list):
        if i >= j or lc1 == lc2:
            continue
        if pt1.distance(pt2) < 0.003 and ward1 == ward2:
            interchanges[(lc1, seq1)].append((lc2, seq2, name2))
            interchanges[(lc2, seq2)].append((lc1, seq1, name1))

print(f"Found {sum(len(v) for v in interchanges.values())} interchange connections")

def build_station_table(lc):
    """Build station table matching Miyoshi Line format exactly."""
    all_stations = stations[stations['line_code'] == lc].sort_values('sequence')
    
    header = '{| class="wikitable sortable" style="margin:auto; text-align:center;"\n'
    header += '! # !! Station !! Sanese !! Ward !! Interchange\n'
    
    rows = []
    for _, row in all_stations.iterrows():
        seq = int(row.get('sequence', 0))
        name = str(row.get('name_en', '')).strip()
        jp = str(row.get('name_jp', '')).strip()
        ward = str(row.get('ward', '')).strip()
        
        ic = interchanges.get((lc, seq), [])
        if ic:
            ic_parts = []
            for other_lc, other_seq, other_name in ic:
                article = line_articles.get(other_lc, '')
                # Use display name without disambiguation
                display = article.replace(' (Okami)', '').replace(' (Okami Metro)', '')
                ic_parts.append(f"{{{{OMSN|{other_lc}|{other_seq:02d}}}}} [[{article}|{display}]]")
            ic_str = '<br>'.join(ic_parts)
        else:
            ic_str = ''
        
        omsn = f"{{{{OMSN|{lc}|{seq:02d}}}}}"
        rows.append(f"|-\n| {omsn} || {name} || {jp} || {ward} || {ic_str}")
    
    return header + '\n'.join(rows) + '\n|}'

# Update all wiki articles
articles_dir = r'B:\02_GIT CONNECTED\wiki\articles'

for lc in ['M', 'T', 'A', 'C', 'B', 'K', 'N', 'I', 'S', 'D', 'H', 'G', 'P']:
    filepath = os.path.join(articles_dir, line_files[lc])
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find table start
    table_start = content.find('{| class="wikitable')
    if table_start == -1:
        table_start = content.find('{|class="wikitable')
    if table_start == -1:
        print(f"  {lc}: No wikitable found!")
        continue
    
    # Find table end
    brace_count = 0
    i = table_start
    while i < len(content):
        if content[i:i+2] == '{|':
            brace_count += 1
            i += 2
        elif content[i:i+2] == '|}':
            brace_count -= 1
            if brace_count == 0:
                table_end = i + 2
                break
            i += 2
        else:
            i += 1
    
    new_table = build_station_table(lc)
    new_content = content[:table_start] + new_table + content[table_end:]
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"  {lc}: Table rebuilt ({len(stations[stations['line_code'] == lc])} stations)")

# Push to wiki
print("\n=== PUSHING TO WIKI ===")
CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'})
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
token = r.json()['query']['tokens']['logintoken']
r = session.post(api_url, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': token, 'format': 'json'
})
print(f"Logged in: {r.json()['login']['result']}")
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrf = r.json()['query']['tokens']['csrftoken']

push_list = [
    ('Miyoshi Line', 'Miyoshi Line.mediawiki'),
    ('Tozai Line (Okami)', 'Tozai Line (Okami).mediawiki'),
    ('Asahi Line', 'Asahi Line.mediawiki'),
    ('Chūō Line (Okami)', 'Chūō Line (Okami).mediawiki'),
    ('Nanboku Line (Okami)', 'Nanboku Line (Okami).mediawiki'),
    ('Tokuyama Line (Okami Metro)', 'Tokuyama Line (Okami Metro).mediawiki'),
    ('Nagata Line', 'Nagata Line.mediawiki'),
    ('Imaichi Line', 'Imaichi Line.mediawiki'),
    ('Shitayanagi Line', 'Shitayanagi Line.mediawiki'),
    ('Tedorigawa Line', 'Tedorigawa Line.mediawiki'),
    ('Hitotsubashi Line', 'Hitotsubashi Line.mediawiki'),
    ('Tokushige Line', 'Tokushige Line.mediawiki'),
    ('Nankō Port Town Line', 'Nankō Port Town Line.mediawiki'),
]

for title, filename in push_list:
    filepath = os.path.join(articles_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    r = session.post(api_url, data={
        'action': 'edit', 'title': title, 'text': content,
        'summary': 'Big station name audit: fixed kanji, renamed stations, standardized table format',
        'token': csrf, 'format': 'json', 'bot': 'true'
    })
    result = r.json()
    if 'error' in result:
        print(f"  ERROR: {title}: {result['error'].get('info', '?')}")
    else:
        rev = result['edit'].get('newrevid', result['edit'].get('revid', '?'))
        print(f"  Pushed: {title} (rev {rev})")

print("\nDone!")
