"""Re-upload SVG with ignorewarnings to overwrite and bust cache."""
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

svg_path = 'B:/02_GIT CONNECTED/wiki/prefectures_wikipedia_style.svg'
with open(svg_path, 'rb') as f:
    svg_content = f.read()

resp = session.post(wiki_url, files={
    'action': (None, 'upload'),
    'filename': (None, 'Prefectures of Okaiken.svg'),
    'comment': (None, 'Re-upload to bust CDN cache - Wikipedia-style colors'),
    'ignorewarnings': (None, '1'),
    'token': (None, csrf_token),
    'format': (None, 'json'),
    'file': ('Prefectures_of_Okaiken.svg', svg_content, 'image/svg+xml'),
}, headers=headers, timeout=300)
result = resp.json()
upload = result.get('upload', {})
print(f"Upload result: {upload.get('result', '?')}")
print(f"Filename: {upload.get('filename', '?')}")
img_url = upload.get('imageinfo', {}).get('url', '?')
print(f"URL: {img_url}")
