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

def get_revisions(title, limit=10):
    """Get revision history for a page"""
    r = S.get(API_URL, params={
        'action': 'query',
        'prop': 'revisions',
        'titles': title,
        'rvprop': 'ids|timestamp|comment|size',
        'rvlimit': limit,
        'format': 'json'
    })
    data = r.json()
    pages = data.get('query', {}).get('pages', {})
    for page_id, page_data in pages.items():
        if 'revisions' in page_data:
            return page_data['revisions']
    return []

def get_old_wikitext(title, revid):
    """Get wikitext at a specific revision"""
    r = S.get(API_URL, params={
        'action': 'parse',
        'oldid': revid,
        'prop': 'wikitext',
        'format': 'json'
    }, timeout=30)
    if r.status_code != 200:
        print(f"    HTTP {r.status_code} for revid {revid}")
        return None
    try:
        data = r.json()
    except:
        print(f"    JSON parse error for revid {revid} (status {r.status_code})")
        return None
    if 'parse' in data:
        return data['parse']['wikitext']['*']
    return None

# The bad push started at revid 23559 (around 2026-07-13 05:23 UTC)
# We need revisions BEFORE that timestamp
CUTOFF_TIMESTAMP = '2026-07-13T05:20:00Z'  # Before our push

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

# Also pull the non-disambiguated versions that were pushed
metro_articles_alt = [
    'Asahi Line',
    'Chūō Line (Okami)',
    'Hitotsubashi Line',
    'Imaichi Line',
    'Miyoshi Line',
    'Nagata Line',
    'Nanboku Line (Okami)',
    'Nankō Port Town Line',
    'Okami Metro',
    'Shitayanagi Line',
    'Tedorigawa Line',
    'Tokuyama Line',
    'Tozai Line (Okami)',
]

save_dir = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pre_edit'
os.makedirs(save_dir, exist_ok=True)

print("=== Pulling PRE-EDIT versions from TALOD ===")
if login():
    # Try both lists
    all_titles = list(set(metro_articles + metro_articles_alt))
    for title in all_titles:
        revs = get_revisions(title, limit=10)
        if not revs:
            print(f"  NOT FOUND: {title}")
            continue

        # Find the last revision before our cutoff
        good_rev = None
        for rev in revs:
            if rev['timestamp'] < CUTOFF_TIMESTAMP:
                good_rev = rev
                break

        if good_rev:
            content = get_old_wikitext(title, good_rev['revid'])
            if content:
                safe_name = title.replace(' ', '_').replace('(', '').replace(')', '').replace('ū', 'u') + '.mediawiki'
                path = os.path.join(save_dir, safe_name)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"  OK: {title} (revid {good_rev['revid']}, {good_rev['timestamp']}, {len(content)} chars)")
            else:
                print(f"  FAIL to get content: {title} (revid {good_rev['revid']})")
        else:
            # All revisions are from today - show what we have
            print(f"  ALL REVS TODAY: {title}")
            for rev in revs[:3]:
                print(f"    revid {rev['revid']} - {rev['timestamp']} - {rev.get('comment', '')[:60]}")

        time.sleep(2)
else:
    print("Cannot login")
