import requests, json, io, sys, time, re, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)
wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

r = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
lt = r.json()['query']['tokens']['logintoken']
r = session.post(wiki_url, data={'action':'login','lgname':config['wiki']['bot_username'],'lgpassword':config['wiki']['bot_password'],'lgtoken':lt,'format':'json'}, headers=headers)
res = r.json()['login']['result']
print('Login:', res)
assert res == 'Success', 'ABORT: login failed'
r = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf = r.json()['query']['tokens']['csrftoken']

INF = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Infrastructure'
PUSH = [
    # 10 main articles
    (INF + r'\Harujima-Naruto Strait Bridge.mediawiki', None),
    (INF + r'\Sanzu-Kochi Link Bridge.mediawiki', None),
    (INF + r'\Sanzu-Kochi Link Tunnel.mediawiki', None),
    (INF + r'\Suzuka Kaikyo Bridge.mediawiki', None),
    (INF + r'\Tosa Kaikyo Bridge.mediawiki', None),
    (INF + r'\Minatojima Tunnel.mediawiki', None),
    (INF + r'\Okami Bay Aqua-Line.mediawiki', None),
    (INF + r'\Shiogami Bridge System.mediawiki', None),
    (INF + r'\Harujima-Shiogami Link Bridges.mediawiki', None),
    (INF + r'\List of fixed links of Okaiken.mediawiki', None),
    # 7 redirects
    (INF + r'\Urayasu-Tajima Kaikyo Bridge.mediawiki', None),
    (INF + r'\Urayasu Undersea Tunnel.mediawiki', None),
    (INF + r'\Suzuka Island Crossing.mediawiki', None),
    (INF + r'\Minatojima Undersea Tunnel.mediawiki', None),
    (INF + r'\Minatojima Strait Great Bridge.mediawiki', None),
    (INF + r'\Minatojima Tunnel South Portal.mediawiki', None),
    (INF + r'\Shiogamishima Strait Bridge.mediawiki', None),
    # 2 fixed hubs
    (INF + r'\Okaiken Jidosha.mediawiki', None),
    (INF + r'\Transport in Okaiken.mediawiki', None),
    # navbox
    (r'B:\02_GIT CONNECTED\wiki\articles\Templates\Template_Expressways of Okaiken.mediawiki', 'Template:Expressways of Okaiken'),
]

success = fail = 0
for i, (path, title_override) in enumerate(PUSH):
    with io.open(path, encoding='utf-8') as f:
        content = f.read()
    if title_override:
        title = title_override
    else:
        m = re.search(r'<!-- WIKI_TITLE: (.*?) -->', content[:300])
        title = m.group(1).strip() if m else os.path.basename(path).replace('.mediawiki', '')
    is_redirect = content.strip().splitlines()[1 if content.startswith('<!--') else 0].startswith('#REDIRECT')
    summary = ('Redirect to target article (Takeru fixed-links cluster)' if is_redirect
               else 'Fixed-link article cluster: GPKG-grounded crossing history (Takeru, Phase 1)')
    ok = False
    for attempt in range(3):
        try:
            r = session.post(wiki_url, data={'action':'edit','title':title,'text':content,
                'summary':summary,'bot':True,'token':csrf,'format':'json'}, headers=headers, timeout=120)
            result = r.json()
            if 'edit' in result:
                print(f'[{i+1}/{len(PUSH)}] OK: {title} - {result["edit"].get("newrevid", result["edit"].get("result"))}')
                success += 1; ok = True; break
            err = str(result.get('error', result))[:200]
            if 'ratelimited' in err:
                print('  rate limited, waiting 30s'); time.sleep(30); continue
            print(f'[{i+1}/{len(PUSH)}] FAIL: {title} - {err}'); break
        except Exception as e:
            print(f'[{i+1}/{len(PUSH)}] ERROR: {title} - {e}'); time.sleep(10)
    fail += 0 if ok else 1
    time.sleep(5)

print(f'\n=== DONE === Success: {success}, Failed: {fail}')
