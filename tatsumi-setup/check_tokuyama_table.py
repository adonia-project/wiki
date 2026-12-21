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

content = pull_article('Tokuyama Line')
if content:
    # Find the station table
    table_match = re.search(r'\{\| class="wikitable.*?\n(.*?)\n\|\}', content, re.DOTALL)
    if table_match:
        table = table_match.group(0)
        print("=== TOKUYAMA LINE TABLE ===")
        print(table[:3000])
    else:
        print("No wikitable found — printing full article:")
        print(content[:4000])
