import requests, json, sys, re, time
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
login_token = r.json()['query']['tokens']['logintoken']
r = S.post(API_URL, data={'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': login_token, 'format': 'json'})
print(f"Login: {r.json().get('login', {}).get('result')}")

r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
edit_token = r.json()['query']['tokens']['csrftoken']

def pull_article(title):
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    return data['parse']['wikitext']['*'] if 'parse' in data else None

def push_article(title, text, summary):
    r = S.post(API_URL, data={'action': 'edit', 'title': title, 'text': text,
        'token': edit_token, 'summary': summary, 'format': 'json', 'bot': '1'})
    result = r.json()
    if 'edit' in result and result['edit']['result'] == 'Success':
        print(f"  Pushed '{title}' — revid {result['edit'].get('newrevid', '?')}")
        return True
    else:
        print(f"  FAILED '{title}': {result}")
        return False

# Fix 1: Tedorigawa — fix logo format
print("=== Fixing Tedorigawa Line logo format ===")
content = pull_article('Tedorigawa Line')
if content:
    content = content.replace(
        '| logo = [[File:Okami Metro Tedorigawa line symbol.svg|50px]]',
        '| logo = Okami Metro Tedorigawa line symbol.svg\n| logosize = 50px'
    )
    push_article('Tedorigawa Line', content, 'Fix infobox logo format to match other lines')
    time.sleep(3)

# Fix 2: Asahi — fix "Higashi, Okami" → "Higashi-ku, Okami"
print("\n=== Fixing Asahi Line Higashi locations ===")
content = pull_article('Asahi Line')
if content:
    content = content.replace('Higashi, Okami', 'Higashi-ku, Okami')
    push_article('Asahi Line', content, 'Fix Location: Higashi → Higashi-ku, Okami')
    time.sleep(3)

# Fix 3: Check Tokuyama Line — pull and inspect
print("\n=== Checking Tokuyama Line ===")
content = pull_article('Tokuyama Line')
if content:
    print(f"  Length: {len(content)} chars")
    # Print first 800 chars to see structure
    print("  First 800 chars:")
    print(content[:800])
    print("  ...")
    # Check for infobox
    if '{{Infobox rail line' in content:
        print("  OK: Infobox found")
    else:
        print("  WARNING: No Infobox rail line found!")
    # Check for table
    if 'wikitable' in content:
        print("  OK: Wikitable found")
    else:
        print("  WARNING: No wikitable found!")
    # Check for logo
    if 'logo' in content:
        print("  OK: logo field found")
    else:
        print("  WARNING: No logo field found!")
    # Check for Location
    if 'Location' in content:
        print("  OK: Location column found")
    else:
        print("  WARNING: No Location column found!")
    # Check for -ku
    if '-ku, Okami' in content:
        print("  OK: -ku format found")
    else:
        print("  WARNING: No -ku format found!")
