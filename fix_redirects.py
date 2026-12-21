import json, requests, sys, time

sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    config = json.load(f)

API = 'https://talod.miraheze.org/w/api.php'
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

# Login
r = session.get(API, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
logintoken = r.json()['query']['tokens']['logintoken']
r = session.post(API, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': logintoken, 'format': 'json'
})
print('Login:', r.json()['login']['result'])

# Get CSRF token
r = session.get(API, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrftoken = r.json()['query']['tokens']['csrftoken']

# Articles that had their redirects overwritten - restore them
# Map: non-macron title -> redirect target (macron title)
redirects = {
    'Kiichiro Hiranuma': 'Kiichirō Hiranuma',
    'Kentaro Tokuyama': 'Kentarō Tokuyama',
    'Junichiro Okazaki': 'Junichirō Okazaki',
    'Ichiro Hatoyama': 'Ichirō Hatoyama',
    'Fumio Goto': 'Fumio Gotō',
    'Takeo Fukuda': 'Fukuda Takeo',
    'Takaaki Kato': 'Katō Takaaki',
    'Tago Shoka': 'Tago Shōka',
    'Tadahisa Johei': 'Tadahisa Jōhei',
    'Ryuichi Koyanagi': 'Ryūichi Koyanagi',
    'Reijiro Wakatsuki': 'Reijirō Wakatsuki',
    'Reijiro Masuko': 'Reijirō Masuko',
    'Masazumi Kato': 'Katō Masazumi',
    'Revolution The Chosen One': 'Revolution: The Chosen One',
}

# Special cases - these need different handling
special = {
    'Nakamizu': None,  # Need to check what it should be
    'AFA World Cup': None,  # Need to check what it should be
}

for title, target in redirects.items():
    redirect_text = f'#REDIRECT [[{target}]]'
    r = session.post(API, data={
        'action': 'edit', 'title': title,
        'text': redirect_text, 'bot': True,
        'summary': f'Restore redirect to [[{target}]] (reverting auto-sync overwrite)',
        'token': csrftoken, 'format': 'json'
    }, timeout=30)
    result = r.json()
    if 'edit' in result:
        print(f'OK: {title} -> {target}')
    else:
        print(f'FAIL: {title} - {result}')
    time.sleep(1)

# Check Nakamizu and AFA World Cup current state
for title in ['Nakamizu', 'AFA World Cup']:
    r = session.get(API, params={
        'action': 'query', 'titles': title,
        'prop': 'revisions', 'rvprop': 'content|comment',
        'rvlimit': 3, 'format': 'json'
    }, timeout=30)
    pages = r.json()['query']['pages']
    for pid, page in pages.items():
        if 'revisions' in page:
            rev = page['revisions'][0]
            content = rev['*'][:200]
            comment = rev.get('comment', '')[:80]
            print(f'CHECK {title}: comment="{comment}" content="{content}"')
