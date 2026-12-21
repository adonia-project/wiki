# -*- coding: utf-8 -*-
import requests

API = 'https://talod.miraheze.org/w/api.php'
s = requests.Session()
s.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

out = []
r = s.get(API, params={'action':'query','list':'search','srsearch':'Novato','srlimit':'10','format':'json'}, timeout=30)
for hit in r.json()['query']['search']:
    out.append('%s (revid %s)' % (hit['title'], hit['revid']))
    # snippet
    out.append('   ' + hit['snippet'][:250].replace('<span class="searchmatch">','[').replace('</span>',']'))
    out.append('')

with open(r'B:\02_GIT CONNECTED\wiki\temp_novato.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('done')
