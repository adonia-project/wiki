import requests, json, sys, re
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
login_token = r.json()['query']['tokens']['logintoken']
r = S.post(API_URL, data={'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': login_token, 'format': 'json'})

def pull_article(title):
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    return data['parse']['wikitext']['*'] if 'parse' in data else None

# Check Asahi Line — find all station rows
print("=== ASAHI LINE STATION ROWS ===")
content = pull_article('Asahi Line')
if content:
    # Find all OMSN patterns
    rows = re.findall(r'\{\{OMSN\|A\|(\d{2})\}\}\s*\|\|\s*(.*?)(?=\s*\|\|)', content)
    print(f"  Found {len(rows)} station rows:")
    for seq, name in rows:
        print(f"    A{seq}: {name}")

# GIS data for A line
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    gis = json.load(f)

print("\n=== GIS A LINE STATIONS ===")
a_stations = gis['metro']['A']
for s in a_stations:
    print(f"    A{s['sequence']:02d}: {s['name_en']}")

# Check Okami Metro main article — find the line table
print("\n=== OKAMI METRO MAIN ARTICLE — LINE TABLE ===")
metro = pull_article('Okami Metro')
if metro:
    # Find the line table section
    # Look for the table with line codes
    table_match = re.search(r'\{\| class="wikitable.*?\n(.*?)\n\|\}', metro, re.DOTALL)
    if table_match:
        table = table_match.group(1)
        print("  Table found:")
        print(table[:3000])
    else:
        print("  No wikitable found — searching for line references...")
        # Find all line code references
        for code in ['A', 'B', 'C', 'D', 'G', 'H', 'I', 'K', 'M', 'N', 'P', 'S', 'T']:
            # Search for patterns like "| A ||" or "| A |"
            matches = re.findall(rf'\|\s*{code}\s*\|\|', metro)
            if matches:
                print(f"    {code}: {len(matches)} matches")
