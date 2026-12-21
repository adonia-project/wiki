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
    if r.json().get('login', {}).get('result') == 'Success':
        print("Login successful")
        return True
    return False

def get_pre_edit_content(title, cutoff='2026-07-13T05:20:00Z'):
    """Get the last revision before cutoff using rvprop=content"""
    r = S.get(API_URL, params={
        'action': 'query',
        'prop': 'revisions',
        'titles': title,
        'rvprop': 'ids|timestamp|content',
        'rvlimit': 10,
        'rvdir': 'older',
        'format': 'json'
    }, timeout=30)
    try:
        data = r.json()
    except:
        print(f"    JSON error for {title}")
        return None, None

    pages = data.get('query', {}).get('pages', {})
    for page_id, page_data in pages.items():
        if 'revisions' in page_data:
            for rev in page_data['revisions']:
                if rev['timestamp'] < cutoff:
                    content = rev.get('*', '')
                    return content, rev['revid']
            # No rev before cutoff - show what we have
            return None, page_data['revisions'][0]['revid']
    return None, None

# All articles that were pushed today
all_articles = [
    'Miyoshi Line',
    'Asahi Line',
    'Asahi Line (Okami)',
    'Chūō Line (Okami)',
    'Chuo Line (Okami)',
    'Hitotsubashi Line',
    'Hitotsubashi Line (Okami)',
    'Imaichi Line',
    'Imaichi Line (Okami)',
    'Nagata Line',
    'Nagata Line (Okami)',
    'Nanboku Line (Okami)',
    'Nankō Port Town Line',
    'Port Town Line (Okami)',
    'Okami Metro',
    'Shitayanagi Line',
    'Shitayanagi Line (Okami)',
    'Tedorigawa Line',
    'Tedorigawa Line (Okami)',
    'Tokuyama Line',
    'Tokuyama Line (Okami)',
    'Tozai Line (Okami)',
    'Tokushige Line (Okami)',
    'Urban transport in Okami',
]

save_dir = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pre_edit'
os.makedirs(save_dir, exist_ok=True)

print("=== Pulling PRE-EDIT versions from TALOD (method 2) ===")
if login():
    for title in all_articles:
        content, revid = get_pre_edit_content(title)
        if content is not None:
            safe_name = title.replace(' ', '_').replace('(', '').replace(')', '').replace('ū', 'u') + '.mediawiki'
            path = os.path.join(save_dir, safe_name)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  OK: {title} (revid {revid}, {len(content)} chars)")
        elif revid is not None:
            print(f"  ALL TODAY: {title} (only revid {revid} exists)")
        else:
            print(f"  NOT FOUND: {title}")
        time.sleep(2)
else:
    print("Cannot login")
