import requests, sys, os, json, time
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
BOT_USER = config['wiki']['bot_username']
BOT_PASS = config['wiki']['bot_password']

S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

def login():
    r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
    login_token = r.json()['query']['tokens']['logintoken']
    r = S.post(API_URL, data={'action': 'login', 'lgname': BOT_USER, 'lgpassword': BOT_PASS, 'lgtoken': login_token, 'format': 'json'})
    return r.json().get('login', {}).get('result') == 'Success'

def pull_article(title):
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    if 'parse' in data:
        return data['parse']['wikitext']['*']
    return None

save_dir = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_current'
os.makedirs(save_dir, exist_ok=True)

titles = [
    'Okami Metro',
    'Miyoshi Line',
    'Nanboku Line (Okami)',
]

print("=== Pulling current articles from TALOD ===")
if login():
    for title in titles:
        content = pull_article(title)
        if content:
            safe = title.replace(' ', '_').replace('(', '').replace(')', '') + '.mediawiki'
            path = os.path.join(save_dir, safe)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  OK: {title} ({len(content)} chars)")
        else:
            print(f"  NOT FOUND: {title}")
        time.sleep(2)
