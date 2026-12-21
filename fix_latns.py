"""Fix latNS from N to S for all Okaiken city pushpin maps.

All Okaiken cities are in the Southern Hemisphere, so latNS should be S.
The previous script incorrectly set latNS = N because it used positive
latitude values instead of negative.
"""
import requests, json, sys, re, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

CITIES = [
    "Shinagawa, Miyagi",
    "Okami",
    "Minatojima",
    "Mito",
    "Toyozawa",
    "Aizawa, Aizawa",
    "Hinomae",
]

# ── Login ──────────────────────────────────────────────────────────────────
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

for city_name in CITIES:
    print(f"\nProcessing: {city_name}")
    
    resp = session.get(wiki_url, params={
        'action': 'query', 'titles': city_name, 'prop': 'revisions',
        'rvprop': 'content', 'format': 'json'
    }, headers=headers)
    
    data = resp.json()
    pages = data['query']['pages']
    page_id = list(pages.keys())[0]
    
    if page_id == '-1' or 'revisions' not in pages[page_id]:
        print(f"  SKIP: Page not found")
        continue
    
    content = pages[page_id]['revisions'][0]['*']
    
    # Fix latNS = N → latNS = S (Okaiken is in the Southern Hemisphere)
    # Handle both padded and compact formats
    fixed = re.sub(r'(\|\s+latNS\s*=\s*)N', r'\1S', content)
    
    if fixed == content:
        # Check if latNS is already S
        if re.search(r'latNS\s*=\s*S', content):
            print(f"  Already correct (latNS = S)")
        else:
            print(f"  WARNING: latNS not found or unexpected value")
        continue
    
    # Push the fix
    resp = session.post(wiki_url, data={
        'action': 'edit',
        'title': city_name,
        'text': fixed,
        'summary': f'Fix latNS: N → S (Okaiken is in the Southern Hemisphere)',
        'bot': True,
        'token': csrf_token,
        'format': 'json'
    }, headers=headers, timeout=180)
    
    result = resp.json()
    if 'edit' in result:
        revid = result['edit'].get('newrevid', result['edit'].get('result', '?'))
        print(f"  OK: Fixed latNS N→S (revid {revid})")
    else:
        print(f"  FAIL: {result}")

print("\nDone!")
