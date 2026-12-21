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

# Get the old revision using revids parameter
r = session.get(api_url, params={
    'action': 'query', 'revids': 15302, 'prop': 'revisions',
    'rvprop': 'content', 'format': 'json'
})
data = r.json()
print(f"Response keys: {list(data.keys())}")
if 'query' in data and 'pages' in data['query']:
    for pageid, page in data['query']['pages'].items():
        if 'revisions' in page:
            old_wikitext = page['revisions'][0]['*']
            output_path = r'B:\02_GIT CONNECTED\wiki\articles\Okami Metro OLD.mediawiki'
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(old_wikitext)
            print(f"Old version saved: {len(old_wikitext)} characters")
            print(f"First 1000 chars:\n{old_wikitext[:1000]}")
        else:
            print(f"No revisions in page: {page}")
else:
    print(f"Unexpected response: {str(data)[:500]}")
