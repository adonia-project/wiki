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

# Upload SVG to wiki
svg_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\Okami Metro Map.svg'

with open(svg_path, 'rb') as f:
    svg_content = f.read()

print(f"SVG size: {len(svg_content)} bytes")

# Upload via MediaWiki API
r = session.post(api_url, data={
    'action': 'upload',
    'filename': 'Okami Metro Map.svg',
    'comment': 'Okami Metro system map generated from GIS data',
    'text': 'Schematic map of the Okami Metro system, showing all 13 lines and 412 stations. Generated from GeoPackage data.',
    'token': csrf,
    'format': 'json',
    'ignorewarnings': '1'
}, files={'file': ('Okami Metro Map.svg', svg_content, 'image/svg+xml')})

result = r.json()
if 'error' in result:
    print(f"ERROR: {result['error']}")
elif 'upload' in result:
    upload_result = result['upload']['result']
    if upload_result == 'Success':
        print(f"Uploaded 'Okami Metro Map.svg' successfully!")
        print(f"  URL: {result['upload'].get('url', 'unknown')}")
    else:
        print(f"Upload result: {upload_result}")
        print(f"  Warnings: {result['upload'].get('warnings', 'none')}")
else:
    print(f"Unexpected response: {str(result)[:500]}")
