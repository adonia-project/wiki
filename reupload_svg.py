"""Delete and re-upload SVG to bust CDN cache."""
import requests, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)
wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

# Login
login_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = login_resp.json()['query']['tokens']['logintoken']
session.post(wiki_url, data={'action':'login','lgname':config['wiki']['bot_username'],'lgpassword':config['wiki']['bot_password'],'lgtoken':login_token,'format':'json'}, headers=headers)

csrf_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']

# Delete the file
resp = session.post(wiki_url, data={
    'action': 'delete',
    'title': 'File:Prefectures of Okaiken.svg',
    'reason': 'Re-uploading to bust CDN cache',
    'token': csrf_token,
    'format': 'json'
}, headers=headers)
result = resp.json()
print(f"Delete: {result}")

# Re-upload
svg_path = 'B:/02_GIT CONNECTED/wiki/prefectures_wikipedia_style.svg'
with open(svg_path, 'rb') as f:
    svg_content = f.read()

resp = session.post(wiki_url, files={
    'action': (None, 'upload'),
    'filename': (None, 'Prefectures of Okaiken.svg'),
    'comment': (None, 'Wikipedia-style colors: blue sea, white land, thin grey boundaries'),
    'token': (None, csrf_token),
    'format': (None, 'json'),
    'file': ('Prefectures_of_Okaiken.svg', svg_content, 'image/svg+xml'),
}, headers=headers, timeout=300)
result = resp.json()
upload = result.get('upload', {})
print(f"Upload result: {upload.get('result', '?')}")
print(f"Upload filename: {upload.get('filename', '?')}")
print(f"Upload URL: {upload.get('imageinfo', {}).get('url', '?')}")
