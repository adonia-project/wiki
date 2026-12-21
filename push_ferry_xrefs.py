import requests, json, os, sys, io, time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)
wiki_url = config['wiki']['url']; bot_user = config['wiki']['bot_username']; bot_pass = config['wiki']['bot_password']
ROOT = 'B:/02_GIT CONNECTED/wiki/articles'

session = requests.Session(); headers = {'User-Agent': 'Takeru-Sync/1.0'}; csrf_token = None

def login():
    global csrf_token
    r = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
    lt = r.json()['query']['tokens']['logintoken']
    r = session.post(wiki_url, data={'action':'login','lgname':bot_user,'lgpassword':bot_pass,'lgtoken':lt,'format':'json'}, headers=headers)
    res = r.json()['login']['result']; print('Login:', res)
    if res == 'Aborted': print('(already authenticated)')
    elif res != 'Success': print('ABORT'); sys.exit(1)
    r = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
    csrf_token = r.json()['query']['tokens']['csrftoken']
login()

OLD1 = "Primary ferry operators include [[Aiharu Ferry]], [[Yagikoshu Ferry]], [[Ishijima Ferry Co.]], and [[Blue Harujima]]."
NEW1 = ("Primary ferry operators include [[Aiharu Ferry]], [[Yagikoshu Ferry]], [[Ishijima Ferry Co.]], and [[Blue Harujima]], "
        "joined by the island-group carriers [[Sananami Kaiun]], [[Hakugō Kisen]] and [[Nanpō Ferry]] and the overnight specialist "
        "[[Aozora Kisen]]; the eight are coordinated through the [[Okaiken Long-Distance Ferry Association]]. Sixteen of the crossings "
        "are designated as numbered expressway ferry corridors (the [[F-1 Expressway|F-series]]), integrated with the national motorway "
        "network and the [[Oka-Pass]] tolling system.")

OLD2 = "The major ferry operators include [[Aiharu Ferry]], [[Yagikoshu Ferry]], [[Ishijima Ferry Co.]], and [[Blue Harujima]]."
NEW2 = ("The major ferry operators include [[Aiharu Ferry]], [[Yagikoshu Ferry]], [[Ishijima Ferry Co.]], and [[Blue Harujima]], "
        "alongside the island-group carriers [[Sananami Kaiun]], [[Hakugō Kisen]] and [[Nanpō Ferry]] and the overnight specialist [[Aozora Kisen]].")

TARGETS = [
    ('Countries/Okaiken/Infrastructure/Transport in Okaiken.mediawiki', 'Transport in Okaiken', OLD1, NEW1),
    ('Countries/Okaiken/Transport in Okaiken.mediawiki', 'Transport in Okaiken', OLD1, NEW1),
    ('Countries/Okaiken/Okaiken.mediawiki', 'Okaiken', OLD2, NEW2),
]

for rel, title, old, new in TARGETS:
    p = os.path.join(ROOT, rel)
    with open(p, 'r', encoding='utf-8') as f:
        txt = f.read()
    if old not in txt:
        print('SKIP (string not found):', rel); continue
    txt = txt.replace(old, new)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(txt)
    ok = False
    for attempt in range(3):
        r = session.post(wiki_url, data={'action':'edit','title':title,'text':txt,
            'summary':'Cross-reference ferry operators and F-series corridors (Takeru)','bot':True,'token':csrf_token,'format':'json'},
            headers=headers, timeout=180)
        res = r.json()
        if 'edit' in res:
            print('OK', title, res['edit'].get('newrevid','?')); ok = True; break
        elif 'error' in res and res['error'].get('code') == 'badtoken':
            login(); continue
        else:
            print('retry', title, str(res)[:140]); time.sleep(2)
    if not ok:
        print('FAIL', title)
print('done')
