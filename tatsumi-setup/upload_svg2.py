import requests, json, sys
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
print(f"Logged in: {r.json()['login']['result']}")

r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrf = r.json()['query']['tokens']['csrftoken']

svg_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\Okami Metro Map.svg'
with open(svg_path, 'rb') as f:
    svg_content = f.read()

print(f"SVG size: {len(svg_content)} bytes ({len(svg_content)/1024:.0f} KB)")

r = session.post(api_url, data={
    'action': 'upload',
    'filename': 'Okami Metro Map.svg',
    'comment': 'Updated: now includes municipal borders, prefecture borders, and sea background',
    'text': 'System map of the Okami Metro showing all 13 lines and 412 stations, with municipal and prefectural borders. Generated from GeoPackage data.',
    'token': csrf,
    'format': 'json',
    'ignorewarnings': '1'
}, files={'file': ('Okami Metro Map.svg', svg_content, 'image/svg+xml')})

result = r.json()
if 'upload' in result and result['upload']['result'] == 'Success':
    print("Uploaded successfully!")
else:
    print(f"Result: {result}")
