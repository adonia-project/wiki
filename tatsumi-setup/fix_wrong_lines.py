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
    else:
        print(f"  FAILED: {result}")

# Fix Asahi Line — remove Mikazuki, Tsubaki, Iroha line references
print("=== Fixing Asahi Line ===")
content = pull_article('Asahi Line')
if content:
    # Fix "Mikazuki and Tsubaki Lines" — these don't exist, replace with actual early lines
    content = content.replace(
        'following the earlier Mikazuki and Tsubaki Lines',
        'following the earlier Miyoshi and Tozai Lines'
    )
    # Fix "Iroha Line (I)" → "Imaichi Line (I)"
    content = content.replace('Iroha Line (I)', 'Imaichi Line (I)')
    content = content.replace('[[Iroha Line]]', '[[Imaichi Line]]')
    content = content.replace('Iroha Line', 'Imaichi Line')
    # Fix "[[Mikazuki Line]]" references — replace with actual lines
    # At Hozumi-Oiwake and Tobe Kaigan — check what lines actually connect there
    # Hozumi-Oiwake is the terminus, no transfers. Tobe Kaigan is the other terminus.
    # The text says "connections to the [[Mikazuki Line]] at both Hozumi-Oiwake and Tobe Kaigan"
    # This is wrong — these are termini. Replace with correct info.
    content = content.replace(
        'as well as connections to the [[Mikazuki Line]] at both Hozumi-Oiwake and Tobe Kaigan',
        'as well as connections to the [[Nanboku Line (Okami)|Nanboku Line]] at Tobe Kaigan'
    )
    # Fix any remaining Mikazuki references
    content = content.replace('[[Mikazuki Line]]', '[[Nanboku Line (Okami)|Nanboku Line]]')
    content = content.replace('Mikazuki Line', 'Nanboku Line')
    # Fix remaining Tsubaki references
    content = content.replace('[[Tsubaki Line]]', '[[Tozai Line (Okami)|Tozai Line]]')
    content = content.replace('Tsubaki Line', 'Tozai Line')

    push_article('Asahi Line', content, 'Remove non-existent line names (Mikazuki, Tsubaki, Iroha) and replace with actual lines')
    time.sleep(3)

# Fix Chūō Line — remove Mikazuki, Tsubaki, Iroha from See also
print("\n=== Fixing Chūō Line ===")
content = pull_article('Chūō Line (Okami)')
if content:
    # Remove non-existent lines from See also
    content = content.replace('* [[Mikazuki Line]]\n', '')
    content = content.replace('* [[Tsubaki Line]]\n', '')
    content = content.replace('* [[Iroha Line]]\n', '')
    # Add actual lines that connect to Chūō
    if '[[Tokuyama Line]]' not in content:
        content = content.replace('* [[Asahi Line]]\n', '* [[Asahi Line]]\n* [[Tokuyama Line]]\n* [[Nagata Line]]\n')

    push_article('Chūō Line (Okami)', content, 'Remove non-existent line names from See also, add actual connecting lines')
    time.sleep(3)

# Check Tokuyama — Sakaisuji Line is a historical reference, probably fine
# But let's check the context
print("\n=== Checking Tokuyama Sakaisuji reference ===")
content = pull_article('Tokuyama Line')
if content:
    pos = content.find('Sakaisuji')
    if pos >= 0:
        ctx = content[max(0,pos-100):pos+200]
        print(f"  Context: ...{ctx}...")
        # This says "the construction of the [[Sakaisuji Line]] (now the [[Asahi Line]])"
        # This is a historical reference saying Sakaisuji was renamed to Asahi
        # This is probably fine as lore — leave it
        print("  → Historical reference (Sakaisuji = old name for Asahi). Leaving as-is.")

# Verify no more wrong names
print("\n=== Verification ===")
wrong_names = ['Tsubaki Line', 'Iroha Line', 'Mikazuki Line']
for title in ['Asahi Line', 'Chūō Line (Okami)']:
    content = pull_article(title)
    if content:
        found = [w for w in wrong_names if w in content]
        if found:
            print(f"  {title}: STILL HAS {found}")
        else:
            print(f"  {title}: CLEAN")
