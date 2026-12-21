import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

# Login
r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
login_token = r.json()['query']['tokens']['logintoken']
r = S.post(API_URL, data={'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': login_token, 'format': 'json'})
print(f"Login: {r.json().get('login', {}).get('result')}")

# Get the image URL
r = S.get(API_URL, params={
    'action': 'query',
    'titles': 'File:Okami Metro Miyoshi line symbol.svg',
    'prop': 'imageinfo',
    'iiprop': 'url|mime|size',
    'format': 'json'
})
data = r.json()
pages = data['query']['pages']
for pageid, page in pages.items():
    if 'imageinfo' in page:
        url = page['imageinfo'][0]['url']
        print(f"Image URL: {url}")
        # Fetch the actual SVG
        r2 = S.get(url, timeout=30)
        if r2.status_code == 200:
            svg = r2.text
            print(f"SVG length: {len(svg)} chars")
            # Save it
            with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\miyoshi_roundel.svg', 'w', encoding='utf-8') as f:
                f.write(svg)
            print("Saved to miyoshi_roundel.svg")
            # Print first 2000 chars to see structure
            print("\n=== SVG CONTENT (first 2000 chars) ===")
            print(svg[:2000])
        else:
            print(f"Failed to fetch SVG: {r2.status_code}")
    else:
        print(f"No imageinfo: {page}")
