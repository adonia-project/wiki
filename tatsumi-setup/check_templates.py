import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'})

# Login
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
token = r.json()['query']['tokens']['logintoken']
r = session.post(api_url, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': token, 'format': 'json'
})
print(f"Logged in: {r.json()['login']['result']}")

# Check for OMSN template
r = session.get(api_url, params={
    'action': 'parse', 'page': 'Template:OMSN', 'prop': 'wikitext', 'format': 'json'
})
data = r.json()
if 'parse' in data:
    print(f"\n=== Template:OMSN ===")
    print(data['parse']['wikitext']['*'])
else:
    print(f"\nTemplate:OMSN not found: {data.get('error', {}).get('info', 'unknown')}")

# Check for line color templates
for template_name in ['Template:Okami Metro color', 'Template:OM color', 'Template:Okami Metro line color']:
    r = session.get(api_url, params={
        'action': 'parse', 'page': template_name, 'prop': 'wikitext', 'format': 'json'
    })
    data = r.json()
    if 'parse' in data:
        print(f"\n=== {template_name} ===")
        print(data['parse']['wikitext']['*'])
