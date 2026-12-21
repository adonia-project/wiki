import requests, json, os, time, sys, io, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
bot_user = config['wiki']['bot_username']
bot_pass = config['wiki']['bot_password']

LOG = 'B:/02_GIT CONNECTED/wiki/expressways_push_log.json'
DIR = 'B:/02_GIT CONNECTED/wiki/articles/Countries/Okaiken/Infrastructure'
EXP = os.path.join(DIR, 'expressways')

session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

def login():
    global csrf_token
    r = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
    lt = r.json()['query']['tokens']['logintoken']
    r = session.post(wiki_url, data={'action':'login','lgname':bot_user,'lgpassword':bot_pass,'lgtoken':lt,'format':'json'}, headers=headers)
    res = r.json()['login']['result']
    print('Login:', res)
    if res == 'Aborted':
        print('(already authenticated — continuing with existing session)')
    elif res != 'Success':
        print('ABORT: login failed — no edits attempted')
        sys.exit(1)
    r = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
    csrf_token = r.json()['query']['tokens']['csrftoken']

login()

# Build push list: (full_path, wiki_title)
push_list = []
for fn in sorted(os.listdir(EXP)):
    if not fn.endswith('.mediawiki'):
        continue
    full = os.path.join(EXP, fn)
    with open(full, 'r', encoding='utf-8') as f:
        head = f.read(400)
    m = re.search(r'<!-- WIKI_TITLE: (.*?) -->', head)
    if m:
        title = m.group(1).strip()
    else:
        title = fn.replace('.mediawiki', '').replace('_', ' ')
    # skip redirects-only? No — push everything with a WIKI_TITLE (redirects are cheap to re-push identically)
    push_list.append((full, title))

for fn in ['Expressways in Okaiken.mediawiki', 'Okaiken Jidosha.mediawiki', 'Transport in Okaiken.mediawiki']:
    full = os.path.join(DIR, fn)
    with open(full, 'r', encoding='utf-8') as f:
        head = f.read(400)
    m = re.search(r'<!-- WIKI_TITLE: (.*?) -->', head)
    title = m.group(1).strip() if m else fn.replace('.mediawiki', '')
    push_list.append((full, title))

# Resume log
done, failed = set(), {}
if os.path.exists(LOG):
    with open(LOG, 'r', encoding='utf-8') as f:
        st = json.load(f)
    done = set(st.get('done', []))
    failed = st.get('failed', {})

print(f'{len(push_list)} files queued, {len(done)} already pushed')

success = fail = 0
for i, (full, title) in enumerate(push_list):
    if title in done:
        continue
    with open(full, 'r', encoding='utf-8') as f:
        content = f.read()
    summary = 'Expressway network history expansion: route chronology, link-bridge canon, traffic data (Takeru)'
    ok = False
    for attempt in range(3):
        try:
            r = session.post(wiki_url, data={
                'action':'edit','title':title,'text':content,
                'summary':summary,'bot':True,'token':csrf_token,'format':'json'
            }, headers=headers, timeout=180)
            result = r.json()
            if 'edit' in result:
                revid = result['edit'].get('newrevid', result['edit'].get('result', '?'))
                print(f'[{i+1}/{len(push_list)}] OK: {title} - {revid} ({len(content)} chars)')
                done.add(title); success += 1; ok = True
                break
            else:
                err = str(result.get('error', result))[:200]
                if 'ratelimited' in err:
                    print(f'  rate limited, waiting 30s...'); time.sleep(30); continue
                print(f'[{i+1}/{len(push_list)}] FAIL: {title} - {err}')
                failed[title] = err
                break
        except Exception as e:
            print(f'[{i+1}/{len(push_list)}] ERROR: {title} - {e}')
            time.sleep(10)
    if not ok and title not in failed:
        failed[title] = 'exception'
    fail += 0 if ok else 1
    with open(LOG, 'w', encoding='utf-8') as f:
        json.dump({'done': sorted(done), 'failed': failed}, f)
    if (i+1) % 50 == 0:
        login()  # refresh CSRF
    time.sleep(5)

print('\n=== DONE ===')
print(f'Success: {success}, Failed: {fail}, Already done: {len(done)-success}')
if failed:
    print('Failed titles:', json.dumps(failed, indent=1)[:2000])
