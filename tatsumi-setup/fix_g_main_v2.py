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
    else:
        print(f"  FAILED: {result}")

content = pull_article('Okami Metro')
if content:
    # Find all Type references in the table
    for match in re.finditer(r'Type \w+ \(\d+-car\)', content):
        start = max(0, match.start() - 200)
        context = content[start:match.end() + 20]
        # Find which line this is for
        line_match = re.search(r'\[\[([^\]]*Line)[^\]]*\]\]', context)
        line_name = line_match.group(1) if line_match else '?'
        print(f"  {line_name}: {match.group(0)}")

    # Now find the Tokushige row specifically
    print("\n--- Searching for Tokushige table row ---")
    # The table row starts with | style="text-align:left;" |[[Tokushige Line]]
    tokushige_row = re.search(r'\[\[Tokushige Line\]\].*?Type.*?car\)', content, re.DOTALL)
    if tokushige_row:
        print(f"  Found: {tokushige_row.group(0)[:300]}")
        # Fix it
        old = tokushige_row.group(0)
        new = re.sub(r'Type B \(8-car\)', 'Type A (10-car)', old)
        content = content.replace(old, new)
        push_article('Okami Metro', content, 'Fix Tokushige Line rolling stock: Type B → Type A (10-car)')
    else:
        print("  Could not find Tokushige table row with Type")
        # Try broader search
        t_match = re.search(r'Tokushige.*?Type', content, re.DOTALL)
        if t_match:
            print(f"  Broader match: {t_match.group(0)[:200]}")
