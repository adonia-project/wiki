import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"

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

# Get raw wikitext
r = session.get(api_url, params={
    'action': 'parse', 'page': 'Okami Metro', 'prop': 'wikitext', 'format': 'json'
})
wikitext = r.json()['parse']['wikitext']['*']

output_path = r'B:\02_GIT CONNECTED\wiki\articles\Okami Metro.mediawiki'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(wikitext)

print(f"Pulled raw wikitext: {len(wikitext)} characters")
print(f"Saved to: {output_path}")
