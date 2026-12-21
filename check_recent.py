import json, requests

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

r = session.get(API, params={
    'action': 'query', 'list': 'recentchanges', 
    'rcuser': 'Takeru-Sync', 'rclimit': 15, 
    'rcprop': 'title|timestamp|comment|ids', 'format': 'json'
}, timeout=30)

for rc in r.json()['query']['recentchanges']:
    ts = rc['timestamp']
    title = rc['title']
    comment = rc['comment']
    rcid = rc['rcid']
    print(f"{ts} | {title} | {comment}")

# Also check the Hiranuma page content
r = session.get(API, params={
    'action': 'query', 'titles': 'Kiichiro Hiranuma', 
    'prop': 'revisions', 'rvprop': 'content', 
    'rvlimit': 1, 'format': 'json'
}, timeout=30)
pages = r.json()['query']['pages']
for pid, page in pages.items():
    if 'revisions' in page:
        content = page['revisions'][0]['*']
        # Check for nihongo template - show first 500 chars
        for line in content.split('\n'):
            if 'nihongo' in line.lower() or '??' in line:
                print(f"MACRON ISSUE: {line[:200]}")
