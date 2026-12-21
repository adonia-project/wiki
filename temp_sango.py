# -*- coding: utf-8 -*-
import requests

API = 'https://talod.miraheze.org/w/api.php'
s = requests.Session()
s.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

out = []
r = s.get(API, params={'action':'query','list':'usercontribs','ucuser':'Sango','uclimit':'30','format':'json'}, timeout=30)
for uc in r.json()['query'].get('usercontribs',[]):
    out.append('%s | %s | %s' % (uc['timestamp'], uc['title'], str(uc.get('comment',''))[:100]))

with open(r'B:\02_GIT CONNECTED\wiki\temp_sango.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('done')
