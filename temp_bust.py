# -*- coding: utf-8 -*-
import requests, re, time
API = 'https://talod.miraheze.org/w/api.php'
s = requests.Session(); s.headers.update({'User-Agent':'Takeru-Sync/1.0','Cache-Control':'no-cache','Pragma':'no-cache'})
bust = str(int(time.time()))
for label, extra in [('no bust', {}), ('with bust', {'_': bust}), ('with bust2', {'cb': bust})]:
    p = {'action':'parse','page':'Main Page','prop':'text','format':'json'}
    p.update(extra)
    r = s.get(API, params=p, timeout=60)
    h = r.json()['parse']['text']['*']
    print('%-12s news-new: %-5s dyk-new: %-5s | age header: %s' % (
        label, 'Lacashian bond crisis' in h, 'bo-taoshi' in h, r.headers.get('Age','-')))
    print('    x-cache:', r.headers.get('X-Cache', r.headers.get('CF-Cache-Status','-')))
