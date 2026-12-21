# -*- coding: utf-8 -*-
import requests, json

API = 'https://talod.miraheze.org/w/api.php'
s = requests.Session()
s.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

out = []
for page in ['Main Page', 'Template:Featured article', 'Template:Featured picture', 'Template:In the news', 'Template:Welcome']:
    r = s.get(API, params={'action':'parse','page':page,'prop':'wikitext','format':'json'}, timeout=30)
    d = r.json()
    if 'error' in d:
        out.append('===== %s : ERROR %s =====' % (page, d['error'].get('code')))
        continue
    out.append('===== %s =====' % page)
    out.append(d['parse']['wikitext']['*'])
    out.append('')

with open(r'B:\02_GIT CONNECTED\wiki\temp_mainpage.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('done')
