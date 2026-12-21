"""Update Hinomae infobox: move to Minamiise, Kagami Prefecture.

Change coordinates from Aomori (26.5°S 168.0°E) to a peninsula near
Minamiise, Kagami Prefecture (22.75°S 167.70°E).
Update all related infobox parameters.
"""
import requests, json, sys, re, io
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
print("Logged in successfully.")

# New coordinates: peninsula near Minamiise, Kagami Prefecture
# 22.75°S 167.70°E → DMS: 22°45′0″S 167°42′0″E
NEW_LAT = 22.75
NEW_LON = 167.70
NEW_LATD, NEW_LATM, NEW_LATS = 22, 45, 0
NEW_LONGD, NEW_LONGM, NEW_LONGS = 167, 42, 0
NEW_COORD = "{{coord|22|45|0|S|167|42|0|E|region:OK-14_type:city|display=inline,title}}"

# Fetch current page
resp = session.get(wiki_url, params={
    'action': 'query', 'titles': 'Hinomae', 'prop': 'revisions',
    'rvprop': 'content', 'format': 'json'
}, headers=headers)
data = resp.json()
pages = data['query']['pages']
pid = list(pages.keys())[0]
content = pages[pid]['revisions'][0]['*']
original_len = len(content)

# 1. Update coordinates
content = re.sub(
    r'\|\s+coordinates\s*=\s*\{\{coord\|[^}]+\}\}',
    f'| coordinates = {NEW_COORD}',
    content
)

# 2. Update latd/latm/lats/latNS
content = re.sub(r'(\|\s+latd\s*=\s*)\d+', rf'\g<1>{NEW_LATD}', content)
content = re.sub(r'(\|\s+latm\s*=\s*)\d+', rf'\g<1>{NEW_LATM}', content)
content = re.sub(r'(\|\s+lats\s*=\s*)\d+', rf'\g<1>{NEW_LATS}', content)

# 3. Update longd/longm/longs/longEW
content = re.sub(r'(\|\s+longd\s*=\s*)\d+', rf'\g<1>{NEW_LONGD}', content)
content = re.sub(r'(\|\s+longm\s*=\s*)\d+', rf'\g<1>{NEW_LONGM}', content)
content = re.sub(r'(\|\s+longs\s*=\s*)\d+', rf'\g<1>{NEW_LONGS}', content)

# 4. Update pushpin_map_caption
content = re.sub(
    r'(\|\s+pushpin_map_caption\s*=\s*)[^\n]+',
    r'\1Location in Kagami Prefecture, Okaiken',
    content
)

# 5. Update subdivision_name for prefecture (if it references Aomori)
content = re.sub(r'\[\[Aomori Prefecture\|Aomori\]\]', '[[Kagami Prefecture|Kagami]]', content)
content = re.sub(r'\[\[Aomori Prefecture\]\]', '[[Kagami Prefecture]]', content)

# Push
resp = session.post(wiki_url, data={
    'action': 'edit',
    'title': 'Hinomae',
    'text': content,
    'summary': 'Update location to Minamiise, Kagami Prefecture (peninsula near 22.75°S 167.70°E)',
    'bot': True,
    'token': csrf_token,
    'format': 'json'
}, headers=headers, timeout=180)

result = resp.json()
if 'edit' in result:
    revid = result['edit'].get('newrevid', result['edit'].get('result', '?'))
    print(f"OK: Updated Hinomae (revid {revid}, {len(content)} chars, was {original_len})")
else:
    print(f"FAIL: {result}")

# Verify
resp = session.get(wiki_url, params={
    'action': 'query', 'titles': 'Hinomae', 'prop': 'revisions',
    'rvprop': 'content', 'format': 'json'
}, headers=headers)
data = resp.json()
pages = data['query']['pages']
pid = list(pages.keys())[0]
content = pages[pid]['revisions'][0]['*']

print("\nVerification - map-related params:")
for line in content.split('\n'):
    if any(kw in line.lower() for kw in ['map', 'pushpin', 'latd', 'latm', 'lats', 'latns', 'longd', 'longm', 'longs', 'longew', 'coord', 'subdivision']):
        print(f"  {line.strip()}")
