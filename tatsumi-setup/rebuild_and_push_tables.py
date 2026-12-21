import geopandas as gpd
import sys, os, re, requests, json
from shapely.geometry import Point
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

# Read GIS data
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path, layer='Pkami Metro')

# Line article mapping
line_articles = {
    'M': 'Miyoshi Line',
    'T': 'Tozai Line (Okami)',
    'A': 'Asahi Line',
    'C': 'Chūō Line (Okami)',
    'B': 'Nanboku Line (Okami)',
    'K': 'Tokuyama Line (Okami Metro)',
    'N': 'Nagata Line',
    'I': 'Imaichi Line',
    'S': 'Shitayanagi Line',
    'D': 'Tedorigawa Line',
    'H': 'Hitotsubashi Line',
    'G': 'Tokushige Line',
    'P': 'Nankō Port Town Line',
}

line_files = {
    'M': 'Miyoshi Line.mediawiki',
    'T': 'Tozai Line (Okami).mediawiki',
    'A': 'Asahi Line.mediawiki',
    'C': 'Chūō Line (Okami).mediawiki',
    'B': 'Nanboku Line (Okami).mediawiki',
    'K': 'Tokuyama Line (Okami Metro).mediawiki',
    'N': 'Nagata Line.mediawiki',
    'I': 'Imaichi Line.mediawiki',
    'S': 'Shitayanagi Line.mediawiki',
    'D': 'Tedorigawa Line.mediawiki',
    'H': 'Hitotsubashi Line.mediawiki',
    'G': 'Tokushige Line.mediawiki',
    'P': 'Nankō Port Town Line.mediawiki',
}

line_codes = {
    'M': 'M', 'T': 'T', 'A': 'A', 'C': 'C', 'B': 'B', 'K': 'K',
    'N': 'N', 'I': 'I', 'S': 'S', 'D': 'D', 'H': 'H', 'G': 'G', 'P': 'P'
}

# Build interchange lookup: for each station, find nearby stations on other lines
# within 300m and same ward
print("Building interchange lookup...")
interchanges = defaultdict(list)  # (line_code, seq) -> [(other_line_code, other_seq, other_name)]

station_list = []
for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    point = row.geometry
    station_list.append((lc, seq, name, ward, point))

for i, (lc1, seq1, name1, ward1, pt1) in enumerate(station_list):
    for j, (lc2, seq2, name2, ward2, pt2) in enumerate(station_list):
        if i >= j:
            continue
        if lc1 == lc2:
            continue
        # Check proximity (300m = ~0.003 degrees)
        dist = pt1.distance(pt2)
        if dist < 0.003 and ward1 == ward2:
            interchanges[(lc1, seq1)].append((lc2, seq2, name2))
            interchanges[(lc2, seq2)].append((lc1, seq1, name1))

print(f"Found {sum(len(v) for v in interchanges.values())} interchange connections")

# Build station table for each line
def build_station_table(lc, line_stations):
    """Build a MediaWiki station table from GIS data."""
    all_stations = stations[stations['line_code'] == lc].sort_values('sequence')
    
    rows = []
    for _, row in all_stations.iterrows():
        seq = int(row.get('sequence', 0))
        name = str(row.get('name_en', '')).strip()
        jp = str(row.get('name_jp', '')).strip()
        ward = str(row.get('ward', '')).strip()
        
        # Interchange column
        ic = interchanges.get((lc, seq), [])
        if ic:
            ic_parts = []
            for other_lc, other_seq, other_name in ic:
                article = line_articles.get(other_lc, other_name)
                ic_parts.append(f"{{{{OMSN|{other_lc}|{other_seq:02d}}}}} [[{article}|{line_articles.get(other_lc, '').replace(' (Okami)', '').replace(' (Okami Metro)', '')}]]")
            ic_str = '<br>'.join(ic_parts)
        else:
            ic_str = ''
        
        # Station number with OMSN
        omsn = f"{{{{OMSN|{lc}|{seq:02d}}}}}"
        
        rows.append(f"|-\n| {omsn} || {name} || {jp} || {ward} || {ic_str}")
    
    table = '{| class="wikitable"\n'
    table += '! No. !! Station name !! Kanji !! Ward !! Interchange\n'
    table += '\n'.join(rows)
    table += '\n|}'
    
    return table

# Update wiki articles
articles_dir = r'B:\02_GIT CONNECTED\wiki\articles'

# Which lines have changed stations?
changed_lines = set()
for lc in ['B', 'D', 'G', 'H', 'K', 'N', 'S']:
    changed_lines.add(lc)

# Also update M and T since they have interchanges with changed stations
# Actually, let's just update all lines to be safe
all_lines = ['M', 'T', 'A', 'C', 'B', 'K', 'N', 'I', 'S', 'D', 'H', 'G', 'P']

for lc in all_lines:
    filepath = os.path.join(articles_dir, line_files[lc])
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the station table — look for any {| class="wikitable"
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
    
    old_table = content[table_start:table_end]
    
    # Extract the original table header (first line + header row)
    table_lines = old_table.split('\n')
    header_part = []
    for line in table_lines:
        header_part.append(line)
        if line.startswith('!') and '!!' in line:
            break
        if line.startswith('|-'):
            break
    
    header = '\n'.join(header_part)
    
    # Build new table body
    new_table = build_station_table(lc, [])
    # Replace the generated header with the original header
    new_lines = new_table.split('\n')
    # Find where the data rows start (after the header row)
    data_start = 0
    for i, line in enumerate(new_lines):
        if line.startswith('|-'):
            data_start = i
            break
    
    new_table = header + '\n' + '\n'.join(new_lines[data_start:])
    
    new_content = content[:table_start] + new_table + content[table_end:]
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"  {lc}: Station table updated")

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
        'summary': 'Big station name audit: fixed kanji, renamed stations, updated interchanges',
        'token': csrf, 'format': 'json', 'bot': 'true'
    })
    result = r.json()
    if 'error' in result:
        print(f"  ERROR: {title}: {result['error'].get('info', '?')}")
    else:
        rev = result['edit'].get('newrevid', result['edit'].get('revid', '?'))
        print(f"  Pushed: {title} (rev {rev})")

print("\nDone!")
