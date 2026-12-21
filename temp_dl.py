# -*- coding: utf-8 -*-
import requests

API = 'https://talod.miraheze.org/w/api.php'
s = requests.Session()
s.headers.update({'User-Agent': 'Takeru-Sync/1.0'})
r = s.get(API, params={'action':'query','titles':'File:Novato aerial.png|File:Novato.png','prop':'imageinfo','iiprop':'url|size|mime','format':'json'}, timeout=30)
out = []
for pid, page in r.json()['query']['pages'].items():
    for ii in page.get('imageinfo',[]):
        out.append('%s: %s (%s, %sx%s)' % (page['title'], ii['url'], ii.get('mime'), ii.get('width'), ii.get('height')))
        fn = r'B:\02_GIT CONNECTED\wiki\temp_' + page['title'].replace('File:','').replace(' ','_')
        rr = s.get(ii['url'], timeout=60)
        with open(fn, 'wb') as f:
            f.write(rr.content)
        out.append('  saved: ' + fn + ' (%d bytes)' % len(rr.content))
print('\n'.join(out))
