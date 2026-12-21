import requests, sys, os, json, time
sys.stdout.reconfigure(encoding='utf-8')

# Load config
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
BOT_USER = config['wiki']['bot_username']
BOT_PASS = config['wiki']['bot_password']

S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

def login():
    r = S.get(API_URL, params={
        'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'
    })
    login_token = r.json()['query']['tokens']['logintoken']
    
    r = S.post(API_URL, data={
        'action': 'login', 'lgname': BOT_USER, 'lgpassword': BOT_PASS,
        'lgtoken': login_token, 'format': 'json'
    })
    result = r.json()
    if 'login' in result and result['login']['result'] == 'Success':
        print("Login successful")
        return True
    else:
        print(f"Login failed: {result}")
        return False

def get_edit_token():
    r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
    return r.json()['query']['tokens']['csrftoken']

def push_article(title, content, summary='Created via Takeru (Letta Code auto-sync)'):
    token = get_edit_token()
    r = S.post(API_URL, data={
        'action': 'edit', 'title': title, 'text': content,
        'summary': summary, 'token': token, 'format': 'json',
        'bot': True
    })
    result = r.json()
    if 'edit' in result and result['edit']['result'] == 'Success':
        revid = result['edit'].get('newrevid', result['edit'].get('pageid', '?'))
        print(f"  OK: {title} (revid: {revid})")
        return True
    elif 'edit' in result and result['edit']['result'] == 'nochange':
        print(f"  NOCHANGE: {title}")
        return True
    else:
        print(f"  FAIL: {title} - {result}")
        return False

# Collect articles to push
articles_dir = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken'
articles_to_push = []

# Find all .mediawiki files that are transit-related
for f in os.listdir(articles_dir):
    if f.endswith('.mediawiki'):
        fpath = os.path.join(articles_dir, f)
        # Check if it's a transit/rail article
        keywords = ['metro', 'line', 'railway', 'rail', 'transit', 'transport', 'station', 'OR ']
        if any(kw.lower() in f.lower() for kw in keywords):
            articles_to_push.append((f.replace('.mediawiki', ''), fpath))

# Also check Urban transport article
urban_path = os.path.join(articles_dir, 'Urban transport in Okami.mediawiki')
if os.path.exists(urban_path):
    articles_to_push.append(('Urban transport in Okami', urban_path))

print(f"=== Found {len(articles_to_push)} articles to push ===")
for title, path in articles_to_push:
    print(f"  {title}")

print("\n=== Pushing to TALOD Miraheze ===")
if login():
    for title, path in articles_to_push:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        push_article(title, content)
        time.sleep(5)  # Rate limit
else:
    print("Cannot login")
