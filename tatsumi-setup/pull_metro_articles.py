import requests, sys, os, json, time, re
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
    r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
    login_token = r.json()['query']['tokens']['logintoken']
    r = S.post(API_URL, data={
        'action': 'login', 'lgname': BOT_USER, 'lgpassword': BOT_PASS,
        'lgtoken': login_token, 'format': 'json'
    })
    if r.json().get('login', {}).get('result') == 'Success':
        print("Login successful")
        return True
    print(f"Login failed: {r.json()}")
    return False

def pull_article(title):
    r = S.get(API_URL, params={
        'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'
    })
    data = r.json()
    if 'parse' in data:
        return data['parse']['wikitext']['*']
    return None

# Metro articles on the wiki
metro_articles = [
    'Miyoshi Line',
    'Asahi Line (Okami)',
    'Chuo Line (Okami)',
    'Nanboku Line (Okami)',
    'Tokuyama Line (Okami)',
    'Tokushige Line (Okami)',
    'Shitayanagi Line (Okami)',
    'Hitotsubashi Line (Okami)',
    'Tedorigawa Line (Okami)',
    'Nagata Line (Okami)',
    'Port Town Line (Okami)',
    'Imaichi Line (Okami)',
    'Tozai Line (Okami)',
]

save_dir = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pulls'
os.makedirs(save_dir, exist_ok=True)

print("=== Pulling current versions from TALOD ===")
if login():
    for title in metro_articles:
        content = pull_article(title)
        if content:
            safe_name = title.replace(' ', '_').replace('(', '').replace(')', '') + '.mediawiki'
            path = os.path.join(save_dir, safe_name)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  OK: {title} ({len(content)} chars)")
        else:
            print(f"  NOT FOUND: {title}")
        time.sleep(2)
else:
    print("Cannot login")
