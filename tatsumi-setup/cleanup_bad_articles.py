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

def get_edit_token():
    r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
    return r.json()['query']['tokens']['csrftoken']

def delete_page(title, reason='Duplicate article created in error'):
    token = get_edit_token()
    r = S.post(API_URL, data={
        'action': 'delete', 'title': title,
        'reason': reason, 'token': token, 'format': 'json'
    })
    result = r.json()
    if 'delete' in result:
        print(f"  DELETED: {title}")
        return True
    else:
        print(f"  FAIL: {title} - {result}")
        return False

# Articles that were created today and didn't exist before
bad_articles = [
    'Asahi Line (Okami)',
    'Chuo Line (Okami)',
    'Imaichi Line (Okami)',
    'Nagata Line (Okami)',
    'Port Town Line (Okami)',
    'Shitayanagi Line (Okami)',
    'Tedorigawa Line (Okami)',
    'Tokuyama Line (Okami)',
    'Tokushige Line (Okami)',
]

print("=== Deleting bad duplicate articles ===")
if login():
    for title in bad_articles:
        delete_page(title, 'Duplicate created in error during bad push')
        time.sleep(3)
else:
    print("Cannot login")
