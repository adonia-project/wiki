import requests, json, os, sys, io, re, time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)
wiki_url = config['wiki']['url']
bot_user = config['wiki']['bot_username']
bot_pass = config['wiki']['bot_password']

ART = 'B:/02_GIT CONNECTED/wiki/articles/Countries/Okaiken/Infrastructure/ferries'
IMG = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\07_MAIN WIKI\32_FERRIES'
LOG = 'B:/02_GIT CONNECTED/wiki/ferries_push_log.json'

session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}
csrf_token = None

def login():
    global csrf_token
    r = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
    lt = r.json()['query']['tokens']['logintoken']
    r = session.post(wiki_url, data={'action':'login','lgname':bot_user,'lgpassword':bot_pass,'lgtoken':lt,'format':'json'}, headers=headers)
    res = r.json()['login']['result']
    print('Login:', res)
    if res == 'Aborted':
        print('(already authenticated - continuing)')
    elif res != 'Success':
        print('ABORT: login failed - no edits attempted'); sys.exit(1)
    r = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
    csrf_token = r.json()['query']['tokens']['csrftoken']

login()

TITLE_MAP = {
    'Hakugo Kisen.mediawiki': 'Hakugō Kisen',
    'Nanpo Ferry.mediawiki': 'Nanpō Ferry',
}

# ---- 1. upload logos ----
done, failed = set(), {}
if os.path.exists(LOG):
    with open(LOG, 'r', encoding='utf-8') as f:
        st = json.load(f)
    done = set(st.get('done', [])); failed = st.get('failed', {})

def save_log():
    with open(LOG, 'w', encoding='utf-8') as f:
        json.dump({'done': sorted(done), 'failed': failed}, f, ensure_ascii=False, indent=1)

imgs = [fn for fn in os.listdir(IMG) if fn.lower().endswith('.png')]
print(f'--- uploading {len(imgs)} logos ---')
for fn in imgs:
    key = 'FILE:' + fn
    if key in done:
        continue
    path = os.path.join(IMG, fn)
    ok = False
    for attempt in range(3):
        try:
            with open(path, 'rb') as fh:
                r = session.post(wiki_url, data={
                    'action': 'upload', 'filename': fn,
                    'comment': 'Ferry operator logo (Takeru)', 'token': csrf_token,
                    'format': 'json', 'ignorewarnings': 1
                }, files={'file': (fn, fh, 'image/png')}, headers=headers, timeout=300)
            res = r.json()
            if 'upload' in res and res['upload'].get('result') == 'Success':
                print(f'  OK {fn}')
                done.add(key); ok = True; break
            else:
                print(f'  retry {fn}: {str(res)[:160]}')
        except Exception as e:
            print(f'  err {fn}: {e}')
        time.sleep(2)
    if not ok:
        failed[key] = 'upload failed'
    save_log()

# ---- 2. push articles ----
files = sorted([fn for fn in os.listdir(ART) if fn.endswith('.mediawiki')])
print(f'--- pushing {len(files)} articles ---')
summary = 'New article: Okaiken ferry operators and expressway ferry corridors (Takeru)'
for i, fn in enumerate(files):
    title = TITLE_MAP.get(fn, fn.replace('.mediawiki', ''))
    if title in done:
        continue
    with open(os.path.join(ART, fn), 'r', encoding='utf-8') as f:
        content = f.read()
    ok = False
    for attempt in range(3):
        try:
            r = session.post(wiki_url, data={
                'action': 'edit', 'title': title, 'text': content,
                'summary': summary, 'bot': True, 'token': csrf_token, 'format': 'json'
            }, headers=headers, timeout=180)
            result = r.json()
            if 'edit' in result:
                revid = result['edit'].get('newrevid', '?')
                print(f'[{i+1}/{len(files)}] OK {title} - {revid} ({len(content)} chars)')
                done.add(title); ok = True; break
            elif 'error' in result and result['error'].get('code') == 'badtoken':
                login(); continue
            else:
                print(f'[{i+1}/{len(files)}] retry {title}: {str(result)[:160]}')
        except Exception as e:
            print(f'[{i+1}/{len(files)}] err {title}: {e}')
        time.sleep(2)
    if not ok:
        failed[title] = 'edit failed'
    save_log()

print('DONE. failed:', len(failed))
for k, v in failed.items():
    print('  FAIL', k, v)
