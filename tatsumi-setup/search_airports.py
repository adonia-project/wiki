import sys, requests, json
sys.stdout.reconfigure(encoding='utf-8')
CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)
api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'})
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
token = r.json()['query']['tokens']['logintoken']
r = session.post(api_url, data={'action': 'login', 'lgname': config['wiki']['bot_username'], 'lgpassword': config['wiki']['bot_password'], 'lgtoken': token, 'format': 'json'})

for q in ['Tokuyama', 'Hikari Airport', 'Hirao Airport', 'Itazaki Airport']:
    r = session.get(api_url, params={'action': 'query', 'list': 'search', 'srsearch': q, 'srlimit': 5, 'format': 'json'})
    results = r.json()['query']['search']
    if results:
        print(f'{q}:')
        for result in results:
            title = result['title']
            print(f'  {title}')
    else:
        print(f'{q}: no results')
