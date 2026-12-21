import sys, json, requests; sys.stdout.reconfigure(encoding='utf-8')
UA = 'Takeru-Sync/1.0 (Letta Code auto-sync)'
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json','r') as f: cfg = json.load(f)
S = requests.Session(); S.headers.update({'User-Agent':UA})
lt = S.get(cfg['wiki']['url'], params={'action':'query','meta':'tokens','type':'login','format':'json'}).json()['query']['tokens']['logintoken']
S.post(cfg['wiki']['url'], data={'action':'login','format':'json','lgname':cfg['wiki']['bot_username'],'lgpassword':cfg['wiki']['bot_password'],'lgtoken':lt})

for f in ['File:Okaiken location map.svg','File:Okaiken relief location map.png','File:Okaiken islands map - Harujima.svg']:
    r = S.get(cfg['wiki']['url'], params={'action':'query','format':'json','prop':'imageinfo','titles':f,'iiprop':'url|size'})
    pages = r.json()['query']['pages']
    page = list(pages.values())[0]
    if 'missing' in page:
        print(f'{f}: MISSING')
    else:
        ii = page.get('imageinfo',[{}])[0]
        w = ii.get('width','?')
        h = ii.get('height','?')
        url = ii.get('url','')[:100]
        print(f'{f}: {w}x{h} {url}')
