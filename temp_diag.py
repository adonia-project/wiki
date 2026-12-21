# -*- coding: utf-8 -*-
import requests
API = 'https://talod.miraheze.org/w/api.php'
s = requests.Session(); s.headers.update({'User-Agent':'Takeru-Sync/1.0'})

# extensions
r = s.get(API, params={'action':'query','meta':'siteinfo','siprop':'extensions','format':'json'}, timeout=30)
exts = [e['name'] for e in r.json()['query']['extensions']]
print('Moderation installed:', 'Moderation' in exts)
print('other relevant:', [e for e in exts if e.lower() in ('moderation','flaggedrevs','abusefilter','approvedrevs','pageassessments')])

# Template:News revisions
r = s.get(API, params={'action':'query','prop':'revisions','titles':'Template:News','rvlimit':'6','rvprop':'ids|timestamp|user|comment|size|flags','format':'json'}, timeout=30)
pg = list(r.json()['query']['pages'].values())[0]
print('pageid:', pg.get('pageid'), 'lastrevid:', pg.get('lastrevid'))
for rv in pg['revisions']:
    print('  ', rv['revid'], rv['timestamp'][:16], rv.get('user'), rv['size'], rv.get('comment','')[:50])

# does Template:News render new or old?
r = s.get(API, params={'action':'parse','page':'Template:News','prop':'text','format':'json'}, timeout=60)
h = r.json()['parse']['text']['*']
print('Template:News RENDER -> new:', 'Lacashian bond crisis' in h, '| old:', 'Ntungwe' in h and 'Mou Baa' in h)

# is there a mainspace News page?
r = s.get(API, params={'action':'query','titles':'News|Template:In the news|Template:News','prop':'info','format':'json'}, timeout=30)
for pid,p in r.json()['query']['pages'].items():
    print('%-24s %s' % (p['title'], 'MISSING' if 'missing' in p else 'EXISTS'))
