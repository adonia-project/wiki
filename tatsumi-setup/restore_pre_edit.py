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

def push_article(title, content, summary='Restoring pre-edit version'):
    token = get_edit_token()
    r = S.post(API_URL, data={
        'action': 'edit', 'title': title, 'text': content,
        'summary': summary, 'token': token, 'format': 'json', 'bot': True
    })
    result = r.json()
    if 'edit' in result and result['edit']['result'] == 'Success':
        print(f"  OK: {title}")
        return True
    elif 'edit' in result and result['edit']['result'] == 'nochange':
        print(f"  NOCHANGE: {title}")
        return True
    else:
        print(f"  FAIL: {title} - {result}")
        return False

# Map pre-edit files to wiki titles
file_to_title = {
    'Miyoshi_Line.mediawiki': 'Miyoshi Line',
    'Asahi_Line.mediawiki': 'Asahi Line',
    'Chuō_Line_Okami.mediawiki': 'Chūō Line (Okami)',
    'Hitotsubashi_Line.mediawiki': 'Hitotsubashi Line',
    'Imaichi_Line.mediawiki': 'Imaichi Line',
    'Nagata_Line.mediawiki': 'Nagata Line',
    'Nanboku_Line_Okami.mediawiki': 'Nanboku Line (Okami)',
    'Nankō_Port_Town_Line.mediawiki': 'Nankō Port Town Line',
    'Okami_Metro.mediawiki': 'Okami Metro',
    'Shitayanagi_Line.mediawiki': 'Shitayanagi Line',
    'Tedorigawa_Line.mediawiki': 'Tedorigawa Line',
    'Tokuyama_Line.mediawiki': 'Tokuyama Line',
    'Tozai_Line_Okami.mediawiki': 'Tozai Line (Okami)',
}

pre_edit_dir = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pre_edit'

print("=== Restoring pre-edit versions to TALOD ===")
if login():
    for filename, wiki_title in file_to_title.items():
        filepath = os.path.join(pre_edit_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            push_article(wiki_title, content, 'Restoring pre-edit version (undoing bad push)')
            time.sleep(5)
        else:
            print(f"  SKIP (file not found): {filename}")
else:
    print("Cannot login")
