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

content = pull_article('Okami Metro')
if content:
    # List all type references in the table
    print("=== ALL TYPE REFERENCES IN TABLE ===")
    for match in re.finditer(r'Type \w+ \(\d+-car\)', content):
        start = max(0, match.start() - 300)
        context = content[start:match.end()]
        # Find the line name
        line_match = re.findall(r'\[\[([^\]|]+(?:Line)[^\]]*)\]\]', context)
        line_name = line_match[-1] if line_match else '?'
        print(f"  {line_name}: {match.group(0)}")

    # Check article length
    print(f"\nArticle length: {len(content)} chars")
