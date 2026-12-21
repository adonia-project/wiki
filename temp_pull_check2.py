# -*- coding: utf-8 -*-
import requests

API = 'https://talod.miraheze.org/w/api.php'
s = requests.Session()
s.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

out = []

# images on Wolffrean War
r = s.get(API, params={'action':'query','titles':'Wolffrean War','prop':'images','format':'json'}, timeout=30)
out.append('===== IMAGES ON Wolffrean War =====')
for pid, page in r.json()['query']['pages'].items():
    for img in page.get('images',[]):
        out.append('  ' + img['title'])

# Novato aerial file info
r = s.get(API, params={'action':'query','titles':'File:Novato aerial.png','prop':'imageinfo&iiproperty=url|user|extmetadata'.split('&')[0],'iiproperty':'url|user|size|extmetadata','format':'json'}, timeout=30)
out.append('===== FILE INFO Novato aerial.png =====')
for pid, page in r.json()['query']['pages'].items():
    for ii in page.get('imageinfo',[]):
        out.append('user: ' + str(ii.get('user')))
        out.append('size: ' + str(ii.get('size')))
        em = ii.get('extmetadata',{})
        for k in ['ImageDescription','ObjectName','Categories','Artist']:
            if k in em:
                out.append('%s: %s' % (k, em[k].get('value','')[:300]))

# also pull the file page wikitext (description may be there)
r = s.get(API, params={'action':'parse','page':'File:Novato aerial.png','prop':'wikitext','format':'json'}, timeout=30)
d = r.json()
if 'parse' in d:
    out.append('===== FILE PAGE WIKITEXT =====')
    out.append(d['parse']['wikitext']['*'][:800])

# link check for news + featured blurb
links = ['Wolffrean War','Wolffrea','Front for the Liberation of Ukumfenguza','Rassentrennung','State Mutualism',
         'Alwana','JWG-PNK','Adonian Community','Adonian Community Resolution 4940','Adonian Community Resolution 4935',
         'Balisca','Ayorin','Burawa','Okaiken','Sindewand','Bonande','Yaweka','Ntungwe','Faanhou','Mou Baa',
         'Tide Fund','Kingdom of Ntungwe','Kivukoni','2026 Balboa data center protests','Balboa','G1 Climax 2026',
         'October 2026 Diet emergency resolution on the Wolffrean War','Adonian Community Resolution 4942D',
         'Adonian Community Resolution 4942E','Diet of Okaiken','Mou Baa','President-for-Life','Lauzoi',
         'Wolffrean refugee crisis','Sealift','Wolffrean War evacuation','Aina\'akea','Abyala','Stanisolt',
         'User:Stanisolt','User talk:Stanisolt','2026 Wolffrean missile barrage','Jang Di']
out.append('===== LINK CHECK =====')
for i in range(0, len(links), 40):
    batch = links[i:i+40]
    r = s.get(API, params={'action':'query','titles':'|'.join(l.replace(' ','_') for l in batch),'format':'json'}, timeout=30)
    data = r.json()
    if 'query' not in data:
        out.append('API ERROR: ' + str(data)[:200]); continue
    for pid, page in data['query']['pages'].items():
        t = page.get('title','?')
        out.append(('RED - ' if 'missing' in page else 'OK  - ') + t)

with open(r'B:\02_GIT CONNECTED\wiki\temp_check2.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('done')
