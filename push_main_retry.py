import requests, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    config = json.load(f)
api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'}, timeout=60)
token = r.json()['query']['tokens']['logintoken']
r = session.post(api_url, data={'action': 'login', 'lgname': config['wiki']['bot_username'],
                                'lgpassword': config['wiki']['bot_password'],
                                'lgtoken': token, 'format': 'json'}, timeout=60)
assert r.json().get('login', {}).get('result') == 'Success', r.text
print('logged in')

r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'format': 'json'}, timeout=60)
csrf = r.json()['query']['tokens']['csrftoken']

content = open(r'B:\02_GIT CONNECTED\wiki\articles\G1 Climax 2026.mediawiki', encoding='utf-8').read()
print('local content length:', len(content))
r = session.post(api_url, data={'action': 'edit', 'title': 'G1 Climax 2026',
                                 'text': content, 'token': csrf, 'bot': True,
                                 'format': 'json',
                                 'summary': 'G1 Climax 2026: results through Day 11, standings, upcoming shows, trim See also'},
                 timeout=120)
print('FULL RESPONSE:', r.text)
