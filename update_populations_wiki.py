# -*- coding: utf-8 -*-
"""Push the terrain-checked municipal populations (atlas script 34/35, 17 Dec 2026) into Okaiken wiki pages.
Works on the LIVE wikitext of each page (so later wiki edits are kept), saves it to the local file, then pushes with wiki_push.push().
Rule: a number is replaced only when it equals a municipality's old population exactly (>= 1,000) AND that municipality's
name is on the same line. "approximately NN% concentrated in the prefectural capital" is recomputed on lines where it appears.
Skipped: dated news pages (newspaper issues, daily pages), anything wiki_ignore protects (push() refuses those itself),
member-country folders. Usage: python update_populations_wiki.py [--dry]"""
import sys, os, re, glob, json, time, collections, urllib.request, urllib.parse
import pandas as pd
from wiki_push import push

DRY = '--dry' in sys.argv
CSV = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/OKAIKEN PHYSICAL MAP/OKAIKEN_ATLAS/population/POPULATION_TERRAIN_2026.csv'
API = 'https://talod.miraheze.org/w/api.php'
R = pd.read_csv(CSV); ch = R[(R.new != R.population) & (R.population >= 1000)]
byn = collections.defaultdict(list)
for _, r in ch.iterrows(): byn[int(r.population)].append((r.Name, int(r.new)))
PREF = R.groupby('prefecture').new.sum().astype(int).to_dict()
num = re.compile(r'(?<![\d,.])(\d{1,3}(?:,\d{3})+|\d{4,8})(?![\d,]|\.\d)')
NEWS = re.compile(r'(\d{1,2} (January|February|March|April|May|June|July|August|September|October|November|December) \d{4})|Okami Times|Gazette|Shimbun', re.I)

def fix(text):
    out, n = [], 0
    for l in text.split('\n'):
        def rep(m):
            nonlocal n
            raw = m.group(1); v = int(raw.replace(',', ''))
            for name, new in byn.get(v, []):
                if name in l:
                    n += 1; return f'{new:,}' if ',' in raw else str(new)
            return raw
        l2 = num.sub(rep, l)
        if l2 != l and 'concentrated in the prefectural capital' in l2:
            nums = [int(x.replace(',', '')) for x in num.findall(l2)]
            tot = next((t for t in nums if t in PREF.values()), None)
            cap = re.search(r'\(pop\. ([\d,]+)\)', l2)
            if tot and cap:
                l2 = re.sub(r'approximately \d+% concentrated', f'approximately {round(100 * int(cap.group(1).replace(",", "")) / tot)}% concentrated', l2)
        out.append(l2)
    return '\n'.join(out), n

def live(title):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'revisions', 'rvprop': 'content', 'rvslots': 'main', 'titles': title, 'format': 'json', 'formatversion': 2})
    req = urllib.request.Request(API + '?' + q, headers={'User-Agent': 'Takeru-Sync/2.0'})
    pg = json.loads(urllib.request.urlopen(req).read().decode('utf-8'))['query']['pages'][0]
    return None if pg.get('missing') else pg['revisions'][0]['slots']['main']['content']

files = [f for f in glob.glob('articles/**/*.mediawiki', recursive=True) if not re.search(r'Balisca|Balboa|Burawa|Zong', f)]
by_title = collections.defaultdict(list)
for f in files: by_title[re.sub(r'^Template ', 'Template:', os.path.basename(f)[:-10].replace('_', ' '))].append(f)
cand = []
for t, fs in by_title.items():
    if NEWS.search(t): continue
    txt = open(fs[0], encoding='utf-8').read()
    if fix(txt)[1]: cand.append(t)
print(len(cand), 'pages with old populations')
done, total = [], 0
for t in sorted(cand):
    fs = sorted(by_title[t], key=lambda f: (0 if os.sep + 'Okaiken' + os.sep in f else 1, len(f)))
    try: text = live(t)
    except Exception as e: print('READ FAIL', t, e); continue
    if text is None: print('not on wiki:', t); continue
    new, n = fix(text)
    if not n: continue
    total += n
    if DRY: print(f'{t}: {n}'); continue
    for f in fs: open(f, 'w', encoding='utf-8').write(new)
    r = push(t, fs[0], f'Municipal populations revised against the physical map ({n} figures; prefecture totals unchanged)')
    done.append((t, n, bool(r))); time.sleep(1.0)
print('figures', total, 'pages', len(done) if not DRY else '(dry run)')
json.dump(done, open('update_populations_wiki_log.json', 'w'), indent=1)
