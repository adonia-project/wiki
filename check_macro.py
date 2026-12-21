import json, requests, sys

sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    config = json.load(f)

API = 'https://talod.miraheze.org/w/api.php'
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

r = session.get(API, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
logintoken = r.json()['query']['tokens']['logintoken']
r = session.post(API, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': logintoken, 'format': 'json'
})
print('Login:', r.json()['login']['result'])

# Check Hiranuma page for nihongo/macro issues
r = session.get(API, params={
    'action': 'query', 'titles': 'Kiichiro Hiranuma', 
    'prop': 'revisions', 'rvprop': 'content', 
    'rvlimit': 1, 'format': 'json'
}, timeout=30)
pages = r.json()['query']['pages']
for pid, page in pages.items():
    if 'revisions' in page:
        content = page['revisions'][0]['*']
        for i, line in enumerate(content.split('\n'), 1):
            if 'nihongo' in line.lower() or '??' in line or '\u0100' in line or '\u014d' in line:
                print(f"Line {i}: {line[:200]}")
