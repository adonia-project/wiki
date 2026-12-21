import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'})

r = session.get(api_url, params={
    'action': 'query',
    'titles': 'File:Okami Metro Map.svg',
    'prop': 'imageinfo',
    'iiprop': 'timestamp|size|sha1|url',
    'format': 'json'
})
data = r.json()
pages = data['query']['pages']
for page_id, page in pages.items():
    if 'imageinfo' in page:
        for ii in page['imageinfo']:
            size = ii.get('size', '?')
            sha1 = ii.get('sha1', '?')
            ts = ii.get('timestamp', '?')
            url = ii.get('url', '?')
            print(f"Wiki file size: {size} bytes")
            print(f"SHA1: {sha1}")
            print(f"Timestamp: {ts}")
            print(f"URL: {url}")
    else:
        print(f"No imageinfo. Page: {page}")

# Also check local file
import os, hashlib
local_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\Okami Metro Map.svg'
with open(local_path, 'rb') as f:
    content = f.read()
local_sha1 = hashlib.sha1(content).hexdigest()
print(f"\nLocal file size: {len(content)} bytes")
print(f"Local SHA1: {local_sha1}")
