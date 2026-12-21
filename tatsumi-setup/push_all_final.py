import sys, requests, json, os
sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'})

r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
token = r.json()['query']['tokens']['logintoken']
r = session.post(api_url, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': token, 'format': 'json'
})
login_result = r.json()['login']['result']
print(f"Logged in: {login_result}")

r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrf = r.json()['query']['tokens']['csrftoken']

# Push main article first (with SVG)
articles = [
    ('Okami Metro', r'B:\02_GIT CONNECTED\wiki\articles\Okami Metro.mediawiki'),
    ('Miyoshi Line', r'B:\02_GIT CONNECTED\wiki\articles\Miyoshi Line.mediawiki'),
    ('Tozai Line (Okami)', r'B:\02_GIT CONNECTED\wiki\articles\Tozai Line (Okami).mediawiki'),
    ('Asahi Line', r'B:\02_GIT CONNECTED\wiki\articles\Asahi Line.mediawiki'),
    ('Chūō Line (Okami)', r'B:\02_GIT CONNECTED\wiki\articles\Chūō Line (Okami).mediawiki'),
    ('Nanboku Line (Okami)', r'B:\02_GIT CONNECTED\wiki\articles\Nanboku Line (Okami).mediawiki'),
    ('Tokuyama Line (Okami Metro)', r'B:\02_GIT CONNECTED\wiki\articles\Tokuyama Line (Okami Metro).mediawiki'),
    ('Nagata Line', r'B:\02_GIT CONNECTED\wiki\articles\Nagata Line.mediawiki'),
    ('Imaichi Line', r'B:\02_GIT CONNECTED\wiki\articles\Imaichi Line.mediawiki'),
    ('Shitayanagi Line', r'B:\02_GIT CONNECTED\wiki\articles\Shitayanagi Line.mediawiki'),
    ('Tedorigawa Line', r'B:\02_GIT CONNECTED\wiki\articles\Tedorigawa Line.mediawiki'),
    ('Hitotsubashi Line', r'B:\02_GIT CONNECTED\wiki\articles\Hitotsubashi Line.mediawiki'),
    ('Tokushige Line', r'B:\02_GIT CONNECTED\wiki\articles\Tokushige Line.mediawiki'),
    ('Nankō Port Town Line', r'B:\02_GIT CONNECTED\wiki\articles\Nankō Port Town Line.mediawiki'),
]

for title, filepath in articles:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    r = session.post(api_url, data={
        'action': 'edit', 'title': title, 'text': content,
        'summary': 'Rebuilt station tables with OMSN line icons, added SVG map to main article',
        'token': csrf, 'format': 'json', 'bot': 'true'
    })
    result = r.json()
    if 'error' in result:
        err_info = result['error'].get('info', '?')
        print(f"  ERROR: {title}: {err_info}")
    else:
        rev = result['edit'].get('newrevid', result['edit'].get('revid', '?'))
        print(f"  Pushed: {title} (rev {rev})")

print("Done!")
