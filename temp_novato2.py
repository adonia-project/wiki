# -*- coding: utf-8 -*-
import requests

API = 'https://talod.miraheze.org/w/api.php'
s = requests.Session()
s.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

out = []
# where is the file used?
r = s.get(API, params={'action':'query','list':'imageusage','iutitle':'File:Novato aerial.png','iulimit':'20','format':'json'}, timeout=30)
out.append('===== IMAGE USAGE =====')
for iu in r.json()['query'].get('imageusage',[]):
    out.append('  used in: ' + iu['title'])

# upload log
r = s.get(API, params={'action':'query','list':'logevents','letitle':'File:Novato aerial.png','format':'json'}, timeout=30)
out.append('===== UPLOAD LOG =====')
for le in r.json()['query'].get('logevents',[]):
    out.append('  %s by %s at %s: %s' % (le.get('type'), le.get('user'), le.get('timestamp'), str(le.get('comment',''))[:200]))

# Sango recent uploads (other Novato-related files?)
r = s.get(API, params={'action':'query','list':'allimages','aiprefix':'Novato','ailimit':'20','format':'json'}, timeout=30)
out.append('===== FILES PREFIX Novato =====')
for img in r.json()['query'].get('allimages',[]):
    out.append('  ' + img['title'])

with open(r'B:\02_GIT CONNECTED\wiki\temp_novato2.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('done')
