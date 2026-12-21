# -*- coding: utf-8 -*-
"""Audit all expressway articles: extract wikilinks, check live existence, check map images."""
import io, os, re, json, sys, urllib.request, urllib.parse, time
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Infrastructure'
EXP = os.path.join(BASE, 'expressways')
API = 'https://talod.miraheze.org/w/api.php'

# 1. Extract all mainspace wikilinks from local copies (current with live)
links = set()
map_files = set()
for folder in (EXP, BASE):
    for fn in os.listdir(folder):
        if not fn.endswith('.mediawiki'):
            continue
        with io.open(os.path.join(folder, fn), encoding='utf-8') as f:
            t = f.read()
        for m in re.finditer(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]', t):
            target = m.group(1).strip()
            if ':' in target and not target.startswith('['):
                ns = target.split(':')[0]
                if ns in ('File', 'Image', 'Category', 'Template', 'w', 'Image'):
                    continue
            if target:
                links.add(target)
        for m in re.finditer(r'\| map = (map_[^\s|]+)', t):
            map_files.add(m.group(1).strip())

print(f'unique mainspace links: {len(links)}')
print(f'unique map images referenced: {len(map_files)}')

# 2. Check existence in batches of 50
def api(params):
    url = API + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': 'Takeru-audit/1.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())

missing = set()
all_links = sorted(links)
for i in range(0, len(all_links), 50):
    batch = all_links[i:i+50]
    d = api({'action': 'query', 'titles': '|'.join(batch), 'format': 'json'})
    for pid, pg in d['query']['pages'].items():
        if int(pid) < 0:
            missing.add(pg['title'])
    time.sleep(0.4)

print(f'missing (red) links: {len(missing)}')

# 3. Check map images
map_missing = set()
mf = sorted(map_files)
for i in range(0, len(mf), 50):
    batch = mf[i:i+50]
    titles = '|'.join('File:' + x for x in batch)
    d = api({'action': 'query', 'titles': titles, 'format': 'json'})
    for pid, pg in d['query']['pages'].items():
        if int(pid) < 0:
            map_missing.add(pg['title'].replace('File:', ''))
    time.sleep(0.4)
print(f'missing map images: {len(map_missing)} / {len(mf)}')

# 4. Categorize missing links
cats = {
    'Ferry corridors (F-series)': [], 'Bridges/tunnels/crossings': [],
    'Institutions/operators': [], 'Junctions (JCT)': [], 'Interchanges (IC)': [],
    'Service/Parking areas (SA/PA)': [], 'Bus stops (BS)': [], 'Portals/toll gates': [],
    'Cities/places': [], 'Other': [],
}
for t in sorted(missing):
    if re.match(r'^F-\d', t):
        cats['Ferry corridors (F-series)'].append(t)
    elif re.search(r'(Bridge|Tunnel|Kaikyo|Crossing|Aqua-Line|Link)', t):
        cats['Bridges/tunnels/crossings'].append(t)
    elif re.search(r'(Jidosha|OJ |Expressway Corporation|Authority|Oka-Pass|Shuto|Hanshin)', t):
        cats['Institutions/operators'].append(t)
    elif t.endswith(' JCT'):
        cats['Junctions (JCT)'].append(t)
    elif t.endswith(' IC') or re.search(r'IC$', t):
        cats['Interchanges (IC)'].append(t)
    elif re.search(r'(SA|PA)$', t):
        cats['Service/Parking areas (SA/PA)'].append(t)
    elif t.endswith('BS') or 'Bus Stop' in t:
        cats['Bus stops (BS)'].append(t)
    elif re.search(r'(Portal|TB|Toll)', t):
        cats['Portals/toll gates'].append(t)
    elif re.search(r'(Prefecture|Metropolis|City|Ward|Island|River)$', t) or t in ('Okami',):
        cats['Cities/places'].append(t)
    else:
        cats['Other'].append(t)

out = {'missing': sorted(missing), 'map_missing': sorted(map_missing), 'categories': {k: v for k, v in cats.items()}}
with io.open(r'B:\02_GIT CONNECTED\wiki\expressway_link_audit.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1, ensure_ascii=False)

for k, v in cats.items():
    print(f'\n== {k}: {len(v)} ==')
    for t in v[:25]:
        print('  ', t)
    if len(v) > 25:
        print(f'   ... and {len(v)-25} more')
