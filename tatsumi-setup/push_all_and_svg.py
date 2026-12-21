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

# Get CSRF token
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrf = r.json()['query']['tokens']['csrftoken']

# Upload clean SVG
svg_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\Okami Metro Map.svg'
with open(svg_path, 'rb') as f:
    svg_content = f.read()

print(f"SVG size: {len(svg_content)} bytes")

r = session.post(api_url, data={
    'action': 'upload',
    'filename': 'Okami Metro Map.svg',
    'comment': 'Clean version — removed station labels for readability, lines only with station dots',
    'text': 'Schematic map of the Okami Metro system. All 13 lines and 412 stations. Generated from GeoPackage data.',
    'token': csrf,
    'format': 'json',
    'ignorewarnings': '1'
}, files={'file': ('Okami Metro Map.svg', svg_content, 'image/svg+xml')})

result = r.json()
if 'upload' in result and result['upload']['result'] == 'Success':
    print("Uploaded clean SVG successfully!")
else:
    print(f"Upload result: {result}")

# Now push all 13 line articles
articles = [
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

print(f"\n=== PUSHING LINE ARTICLES ===")
for title, filepath in articles:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    r = session.post(api_url, data={
        'action': 'edit', 'title': title, 'text': content,
        'summary': 'Updated: Infobox rail line, letter-coded station numbers, station tables',
        'token': csrf, 'format': 'json', 'bot': 'true'
    })
    result = r.json()
    if 'error' in result:
        print(f"  ERROR: '{title}': {result['error'].get('info', 'unknown')}")
    else:
        rev_id = result['edit'].get('newrevid', result['edit'].get('revid', '?'))
        print(f"  Pushed: '{title}' (rev {rev_id})")

print("\nDone!")
