# -*- coding: utf-8 -*-
import json, urllib.request, urllib.parse, re, sys
sys.stdout.reconfigure(encoding='utf-8')
API = 'https://talod.miraheze.org/w/api.php'
url = API + '?' + urllib.parse.urlencode({'action':'parse','page':'Harujima-Shiogami Link Bridges','prop':'text','format':'json'})
req = urllib.request.Request(url, headers={'User-Agent':'Takeru-verify/1.0'})
d = json.loads(urllib.request.urlopen(req, timeout=90).read())
html = d['parse']['text']['*']
for m in re.finditer(r'class="error"[^>]*>(.{0,200})', html):
    print('ERROR:', m.group(1)[:200])
# also show context around any error span
i = html.find('class="error"')
if i > 0:
    print()
    print(html[max(0, i-300):i+300])
