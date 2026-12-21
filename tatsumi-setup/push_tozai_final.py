import json, sys, math, re, requests, time
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# CONFIG
# ============================================================
PRE_EDIT_PATH = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pre_edit\Tozai_Line_Okami.mediawiki'
JSON_PATH = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json'
CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
WIKI_TITLE = 'Tozai Line (Okami)'
EDIT_SUMMARY = 'Updated station transfers and stripped tag suffixes'

# ============================================================
# LINE CODE MAPPING (Metro)
# ============================================================
METRO_LINE_INFO = {
    'A': ('Asahi Line', 'Asahi Line'),
    'B': ('Nanboku Line (Okami)', 'Nanboku Line'),
    'C': ('Chūō Line (Okami)', 'Chūō Line'),
    'D': ('Tedorigawa Line', 'Tedorigawa Line'),
    'G': ('Tokushige Line', 'Tokushige Line'),
    'H': ('Hitotsubashi Line', 'Hitotsubashi Line'),
    'I': ('Imaichi Line', 'Imaichi Line'),
    'K': ('Tokuyama Line (Okami Metro)', 'Tokuyama Line'),
    'M': ('Miyoshi Line', 'Miyoshi Line'),
    'N': ('Nagata Line', 'Nagata Line'),
    'P': ('Port Town Line', 'Port Town Line'),
    'S': ('Shitayanagi Line', 'Shitayanagi Line'),
}

# ============================================================
# LOAD DATA
# ============================================================
with open(JSON_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

with open(PRE_EDIT_PATH, 'r', encoding='utf-8') as f:
    article = f.read()

# ============================================================
# BUILD TRANSFER MAP
# ============================================================
def distance(s1, s2):
    return math.sqrt((s1['lat'] - s2['lat'])**2 + (s1['lon'] - s2['lon'])**2)

# Build lookup of all metro stations by code
metro_stations = {}
for line_code in data['metro']:
    for s in data['metro'][line_code]:
        metro_stations[s['code']] = s

# T line stations
t_stations = data['metro']['T']

# 1. Metro-to-metro transfers by coordinate matching (threshold 0.003)
metro_colocations = {}
for ts in t_stations:
    for line_code in data['metro']:
        if line_code == 'T':
            continue
        for other_s in data['metro'][line_code]:
            d = distance(ts, other_s)
            if d < 0.003:
                if ts['code'] not in metro_colocations:
                    metro_colocations[ts['code']] = []
                metro_colocations[ts['code']].append((line_code, other_s['code'], other_s['name_en']))

# 2. OR/private transfers via hub_info
or_private_transfers = {}

for section in ['or', 'private']:
    for line_name in data[section]:
        line_data = data[section][line_name]
        stations = line_data.get('stations', []) if isinstance(line_data, dict) else []
        for s in stations:
            hub = s.get('hub_info')
            if not hub or not isinstance(hub, str):
                continue

            # Parse hub_info for Metro references
            metro_matches = re.findall(r'Metro:\s+([A-Z]{1,2}\d+)\s', hub)
            for metro_ref in metro_matches:
                if metro_ref.startswith('T'):
                    t_code = metro_ref
                    if t_code not in or_private_transfers:
                        or_private_transfers[t_code] = []
                    or_private_transfers[t_code].append((section, line_name, s['name_en']))
                elif metro_ref in metro_stations:
                    ref_station = metro_stations[metro_ref]
                    for ts in t_stations:
                        d = distance(ref_station, ts)
                        if d < 0.003:
                            if ts['code'] not in or_private_transfers:
                                or_private_transfers[ts['code']] = []
                            or_private_transfers[ts['code']].append((section, line_name, s['name_en']))

            # Check for Shinkansen references
            shinkansen_match = re.search(r'Shinkansen:\s*(.+?)(?:\s+\d|;|$)', hub)
            if shinkansen_match:
                for ts in t_stations:
                    d = distance(ts, s)
                    if d < 0.01:
                        if ts['code'] not in or_private_transfers:
                            or_private_transfers[ts['code']] = []
                        or_private_transfers[ts['code']].append(('shinkansen', 'Harujima Shinkansen', s['name_en']))

# 3. OR/private stations at same coordinates as T stations
for section in ['or', 'private']:
    for line_name in data[section]:
        line_data = data[section][line_name]
        stations = line_data.get('stations', []) if isinstance(line_data, dict) else []
        for s in stations:
            for ts in t_stations:
                d = distance(ts, s)
                if d < 0.003:
                    already_listed = False
                    if ts['code'] in or_private_transfers:
                        for (sec, ln, sn) in or_private_transfers[ts['code']]:
                            if sec == section and ln == line_name:
                                already_listed = True
                                break
                    if not already_listed:
                        ts_name_clean = ts['name_en'].replace(' (T)', '')
                        if s['name_en'] == ts_name_clean or d < 0.001:
                            if ts['code'] not in or_private_transfers:
                                or_private_transfers[ts['code']] = []
                            or_private_transfers[ts['code']].append((section, line_name, s['name_en']))

# ============================================================
# BUILD WIKI-FORMATTED TRANSFER STRINGS
# ============================================================
def format_transfers(t_code):
    """Build the wiki-formatted transfer string for a T-line station."""
    parts = []

    # Metro transfers (sorted by line code, then sequence)
    if t_code in metro_colocations:
        metro_entries = []
        for (line_code, other_code, other_name) in metro_colocations[t_code]:
            # Extract sequence number from other_code (e.g., "M14" -> "14")
            seq_match = re.match(r'([A-Z]+)(\d+)', other_code)
            if seq_match:
                line_letter = seq_match.group(1)
                seq_num = seq_match.group(2)
                if line_letter in METRO_LINE_INFO:
                    wiki_name, display_name = METRO_LINE_INFO[line_letter]
                    metro_entries.append((line_letter, seq_num, wiki_name, display_name))

        # Sort by line code, then sequence number
        metro_entries.sort(key=lambda x: (x[0], int(x[1])))
        for (line_letter, seq_num, wiki_name, display_name) in metro_entries:
            parts.append(f'{{{{OMSN|{line_letter}|{seq_num}}}}} [[{wiki_name}|{display_name}]]')

    # OR/private/shinkansen transfers (deduplicated)
    if t_code in or_private_transfers:
        seen = set()
        for (section, line_name, station_name) in or_private_transfers[t_code]:
            key = (section, line_name)
            if key not in seen:
                seen.add(key)
                parts.append(f'[[{line_name}]]')

    return '<br>'.join(parts) if parts else ''

# Build transfer map for all T stations
transfer_map = {}
for ts in t_stations:
    transfer_map[ts['code']] = format_transfers(ts['code'])

# ============================================================
# PROCESS ARTICLE
# ============================================================
# Parse the station table and update it
lines = article.split('\n')
new_lines = []
in_station_table = False
current_station_num = None

for line in lines:
    # Detect station table start
    if '{| class="wikitable sortable"' in line:
        in_station_table = True
        new_lines.append(line)
        continue

    # Detect station table end
    if in_station_table and line.strip() == '|}':
        in_station_table = False
        new_lines.append(line)
        continue

    if in_station_table:
        # Parse station rows
        # Format: | {{OMSN|T|XX}} || StationName || Sanese || Ward || Transfers
        m = re.match(r'\|\s*\{\{OMSN\|T\|(\d+)\}\}\s*\|\|\s*(.*?)\s*\|\|\s*(.*?)\s*\|\|\s*(.*?)\s*\|\|\s*(.*)', line)
        if m:
            seq = int(m.group(1))
            station_name = m.group(2).strip()
            sanese = m.group(3).strip()
            ward = m.group(4).strip()
            old_transfers = m.group(5).strip()

            # Strip (LETTER) tags from station name
            station_name = re.sub(r'\s*\([A-Z]\)\s*$', '', station_name)

            # Get the T code
            t_code = f'T{seq:02d}'

            # Get new transfers
            new_transfers = transfer_map.get(t_code, '')

            new_lines.append(f'| {{{{OMSN|T|{seq:02d}}}}} || {station_name} || {sanese} || {ward} || {new_transfers}')
        else:
            new_lines.append(line)
    else:
        new_lines.append(line)

updated_article = '\n'.join(new_lines)

# ============================================================
# PUSH TO TALOD MIRAHZE
# ============================================================
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
BOT_USER = config['wiki']['bot_username']
BOT_PASS = config['wiki']['bot_password']

S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

def login():
    r = S.get(API_URL, params={
        'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'
    })
    login_token = r.json()['query']['tokens']['logintoken']

    r = S.post(API_URL, data={
        'action': 'login', 'lgname': BOT_USER, 'lgpassword': BOT_PASS,
        'lgtoken': login_token, 'format': 'json'
    })
    result = r.json()
    if 'login' in result and result['login']['result'] == 'Success':
        print("Login successful")
        return True
    else:
        print(f"Login failed: {result}")
        return False

def get_edit_token():
    r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
    return r.json()['query']['tokens']['csrftoken']

def push_article(title, content, summary):
    token = get_edit_token()
    r = S.post(API_URL, data={
        'action': 'edit', 'title': title, 'text': content,
        'summary': summary, 'token': token, 'format': 'json',
        'bot': True
    })
    result = r.json()
    if 'edit' in result and result['edit']['result'] == 'Success':
        revid = result['edit'].get('newrevid', result['edit'].get('pageid', '?'))
        print(f"  OK: {title} (revid: {revid})")
        return True
    elif 'edit' in result and result['edit']['result'] == 'nochange':
        print(f"  NOCHANGE: {title}")
        return True
    else:
        print(f"  FAIL: {title} - {result}")
        return False

# Print summary of changes
print("=== TRANSFER MAP SUMMARY ===")
for ts in t_stations:
    t_code = ts['code']
    transfers = transfer_map.get(t_code, '')
    if transfers:
        print(f"  {t_code} {ts['name_en']}: {transfers}")
    else:
        print(f"  {t_code} {ts['name_en']}: (no transfers)")

print(f"\n=== PUSHING TO TALOD MIRAHZE ===")
print(f"Title: {WIKI_TITLE}")
print(f"Summary: {EDIT_SUMMARY}")
if login():
    push_article(WIKI_TITLE, updated_article, EDIT_SUMMARY)
else:
    print("Cannot login")
