# -*- coding: utf-8 -*-
import json, urllib.request, urllib.parse, sys
sys.stdout.reconfigure(encoding='utf-8')
API = 'https://talod.miraheze.org/w/api.php'
for title in ['Sanzu-Kochi Link Tunnel', 'Harujima-Shiogami Link Bridges', 'List of fixed links of Okaiken', 'Harujima-Naruto Strait Bridge']:
    url = API + '?' + urllib.parse.urlencode({'action':'parse','page':title,'prop':'text','format':'json'})
    req = urllib.request.Request(url, headers={'User-Agent':'Takeru-verify/1.0'})
    d = json.loads(urllib.request.urlopen(req, timeout=90).read())
    html = d['parse']['text']['*']
    bad = []
    for pat in ['Fatal error', 'Expression error', 'UNIQ', 'class="error"', 'Template loop']:
        if pat in html:
            bad.append(pat)
    print(title, '| rendered', len(html), 'chars |', ('CLEAN' if not bad else str(bad)))
