# -*- coding: utf-8 -*-
"""Lore issue 58 (17 Dec 2026): the Ishiwara municipality/island written 塩釜島 (O-4 article) / 塩神島 (municipality list) was romanised
"Shiogamishima", colliding with the main island Shiogamishima (塩上島, own article). It becomes Shiogamajima (塩釜島).
Edits LIVE wikitext, saves locally, pushes. Only the Ishiwara sense is touched:
  - "Shiogamishima Strait" (bridge / link bridges / strait) and the O-4 facilities on the island (IC, PA, SA, -O-53 PA)
  - municipality rows/lists in Ishiwara context (List of municipalities, Ishiwara Prefecture, Harujima)
Pages about the main island (Islands of Okaiken, Regions, Climate, Okaiken, Katsuran, List of islands, Shiogamishima) are not touched."""
import re, json, time, urllib.request, urllib.parse, glob, os, sys
from wiki_push import push, get_session
API = 'https://talod.miraheze.org/w/api.php'
def live(title):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'revisions', 'rvprop': 'content', 'rvslots': 'main', 'titles': title, 'format': 'json', 'formatversion': 2})
    pg = json.loads(urllib.request.urlopen(urllib.request.Request(API + '?' + q, headers={'User-Agent': 'Takeru-Sync/2.0'})).read())['query']['pages'][0]
    return None if pg.get('missing') else pg['revisions'][0]['slots']['main']['content']
FAC = [('Shiogamishima Strait', 'Shiogamajima Strait'), ('Shiogamishima-O-53 PA', 'Shiogamajima-O-53 PA'), ('Shiogamishima IC', 'Shiogamajima IC'),
       ('Shiogamishima PA', 'Shiogamajima PA'), ('Shiogamishima SA', 'Shiogamajima SA')]
def fac(t):
    for a, b in FAC: t = t.replace(a, b)
    return t
def o4(t):
    t = fac(t); return t.replace('|rowspan="6"|[[Shiogamishima]]', '|rowspan="6"|[[Shiogamajima]]')
def munis(t):
    t = t.replace('| [[Shiogamishima]] || 塩神島 || [[Ishiwara Prefecture]]', '| [[Shiogamajima]] || 塩釜島 || [[Ishiwara Prefecture]]')
    return re.sub(r'\* \[\[Shiogamishima\]\] \((Pop\. )?21,271\)', lambda m: f'* [[Shiogamajima]] ({m.group(1) or ""}21,271)', t)
PAGES = {'O-4 Expressway': o4, 'Harujima-Shiogami Link Bridges': fac, 'F-8 Expressway': fac, 'List of fixed links of Okaiken': fac,
         'Expressways in Okaiken': fac, 'Transport in Okaiken': fac, 'Okaiken Jidosha': fac, 'Shiogamishima Strait Bridge': fac,
         'List of municipalities in Okaiken': munis, 'Ishiwara Prefecture': munis, 'Harujima': munis}
local = {}
for f in glob.glob('articles/**/*.mediawiki', recursive=True):
    local.setdefault(os.path.basename(f)[:-10].replace('_', ' '), []).append(f)
for t, fn in PAGES.items():
    txt = live(t)
    if txt is None: print('missing', t); continue
    new = fn(txt)
    if new == txt: print('no change', t); continue
    fs = local.get(t) or [os.path.join('articles', 'Countries', 'Okaiken', t + '.mediawiki')]
    for f in fs: open(f, 'w', encoding='utf-8').write(new)
    push(t, fs[0], 'Ishiwara island/municipality 塩釜島 romanised Shiogamajima (was colliding with the main island Shiogamishima 塩上島)'); time.sleep(1)
# move the bridge article (the wiki queues moves for moderation)
api_post, ct = get_session()
r = api_post({'action': 'move', 'from': 'Shiogamishima Strait Bridge', 'to': 'Shiogamajima Strait Bridge', 'reason': 'Romanisation of 塩釜島 (lore fix)', 'movetalk': '1', 'token': ct})
print('move:', r.get('move', r.get('error', r)))
