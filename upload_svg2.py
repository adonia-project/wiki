"""Upload the Wikipedia-style SVG to the wiki (with overwrite)."""
import requests, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

print("Logging in...")
login_token_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = login_token_resp.json()['query']['tokens']['logintoken']
session.post(wiki_url, data={'action':'login','lgname':config['wiki']['bot_username'],'lgpassword':config['wiki']['bot_password'],'lgtoken':login_token,'format':'json'}, headers=headers)

csrf_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']
print("Logged in.")

svg_path = 'B:/02_GIT CONNECTED/wiki/prefectures_wikipedia_style.svg'
with open(svg_path, 'rb') as f:
    svg_content = f.read()

print(f"Uploading {len(svg_content)} bytes...")

resp = session.post(wiki_url, files={
    'action': (None, 'upload'),
    'filename': (None, 'Prefectures of Okaiken.svg'),
    'comment': (None, 'Wikipedia-style colors: blue sea (#c0d8ef), white land (#fff), thin grey boundaries (#aaa)'),
    'ignorewarnings': (None, '1'),
    'token': (None, csrf_token),
    'format': (None, 'json'),
    'file': ('Prefectures_of_Okaiken.svg', svg_content, 'image/svg+xml'),
}, headers=headers, timeout=300)

result = resp.json()
print(f"Result: {json.dumps(result, indent=2)}")
