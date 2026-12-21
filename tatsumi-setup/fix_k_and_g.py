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

# Fix 1: Tokuyama Line — fix length from 10.5 to 26.9 km and add Type A label
print("=== Fixing Tokuyama Line ===")
content = pull_article('Tokuyama Line')
if content:
    # Fix length
    content = content.replace('{{cvt|10.5|km|mi|abbr=on}}', '{{cvt|26.9|km|mi|abbr=on}}')
    # Add Type A to the stock field if it just says "5000 series"
    content = content.replace(
        '| stock = [[Okami Metro 5000 series|5000 series]]',
        '| stock = [[Okami Metro 5000 series|5000 series]] (Type A, 10-car)'
    )
    push_article('Tokuyama Line', content, 'Fix length (10.5→26.9 km) and add Type A rolling stock label')
    time.sleep(3)

# Fix 2: Okami Metro main article — fix Tokushige Type B → Type A
print("\n=== Fixing Okami Metro main article (G line type) ===")
content = pull_article('Okami Metro')
if content:
    # Find the Tokushige row and fix Type B → Type A
    # The row has "Tokushige Line" ... "Type B (8-car)"
    # Need to be careful to only change the G line, not other Type B lines
    # Find the Tokushige section and replace only there
    tokushige_start = content.find('Tokushige Line')
    if tokushige_start >= 0:
        # Find the next "Type B" after Tokushige
        type_pos = content.find('Type B', tokushige_start)
        if type_pos >= 0 and type_pos < tokushige_start + 500:  # Within 500 chars
            content = content[:type_pos] + 'Type A (10-car)' + content[type_pos + len('Type B (8-car)'):]
            push_article('Okami Metro', content, 'Fix Tokushige Line rolling stock: Type B (8-car) → Type A (10-car)')
        else:
            print("  Could not find Type B near Tokushige Line")
    else:
        print("  Could not find Tokushige Line in main article")
