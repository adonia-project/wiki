# -*- coding: utf-8 -*-
import requests

API = 'https://talod.miraheze.org/w/api.php'
s = requests.Session()
s.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

out = []
for page in ['Template:Featured Article', 'Template:News', 'Template:Picture of the Day']:
    r = s.get(API, params={'action':'parse','page':page,'prop':'wikitext','format':'json'}, timeout=30)
    d = r.json()
    if 'error' in d:
        out.append('===== %s : ERROR %s =====' % (page, d['error'].get('code')))
        continue
    out.append('===== %s =====' % page)
    out.append(d['parse']['wikitext']['*'])
    out.append('')

# verify targets
r = s.get(API, params={'action':'query','titles':'Wolffrean War|File:Novato aerial.png|User:Stanisolt|Aina\'akea|Wolffrea|Aina\'akea|Novato','format':'json'}, timeout=30)
out.append('===== EXISTENCE CHECK =====')
for pid, page in r.json()['query']['pages'].items():
    t = page.get('title','?')
    out.append(('MISSING - ' if 'missing' in page else 'OK - ') + t)

# Wolffrean War intro for the blurb
r = s.get(API, params={'action':'query','titles':'Wolffrean War','prop':'extracts','exintro':'1','explaintext':'1','format':'json'}, timeout=30)
for pid, page in r.json()['query']['pages'].items():
    if 'extract' in page:
        out.append('===== WOLFFREAN WAR INTRO =====')
        out.append(page['extract'][:1200])

with open(r'B:\02_GIT CONNECTED\wiki\temp_templates.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('done')
