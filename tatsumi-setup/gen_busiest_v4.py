import sys, json, re, requests
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

r = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')
prefs = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Okaiken Prefectures 20260608.shp')

def norm(n):
    n = re.sub(r'\s*\([A-Z]+\)\s*','',n)
    return n.replace('-','').replace(' ','').replace('(','').replace(')','').lower()

# Wiki links for lines that exist
LINE_LINKS = {
    # Metro
    'Miyoshi': '[[Miyoshi Line|Miyoshi]]',
    'Tozai': '[[Tozai Line (Okami)|Tozai]]',
    'Asahi': '[[Asahi Line|Asahi]]',
    'Chuo': '[[Chuo Line (Okami)|Chuo]]',
    'Nanboku': '[[Nanboku Line (Okami)|Nanboku]]',
    'Tokuyama': '[[Tokuyama Line (Okami Metro)|Tokuyama]]',
    'Nagata': '[[Nagata Line|Nagata]]',
    'Imaichi': '[[Imaichi Line|Imaichi]]',
    'Shitayanagi': '[[Shitayanagi Line|Shitayanagi]]',
    'Tedorigawa': '[[Tedorigawa Line|Tedorigawa]]',
    'Hitotsubashi': '[[Hitotsubashi Line|Hitotsubashi]]',
    'Tokushige': '[[Tokushige Line|Tokushige]]',
    'Port Town': '[[Nanko Port Town Line|Port Town]]',
    # Private
    'Akitetsu Akita Line': '[[Akitetsu Akita Line|Akitetsu Akita]]',
    'Akitetsu Naraha Line': '[[Akitetsu Naraha Line|Akitetsu Naraha]]',
    'Akitetsu Yunohara Line': '[[Akitetsu Yunohara Line|Akitetsu Yunohara]]',
    'Sanshi Main Line': '[[Sanshi Main Line|Sanshi Main]]',
    'Sanshi Mikami Line': '[[Sanshi Mikami Line|Sanshi Mikami]]',
    'Yometsu Main Line': '[[Yometsu Main Line|Yometsu Main]]',
    'Yometetsu Hijikawa Line': '[[Yometetsu Hijikawa Line|Yometetsu Hijikawa]]',
    'Fukukyu Fukushima Line': '[[Fukukyu Fukushima Line|Fukukyu Fukushima]]',
    'Fukukyu Tomioka Line': '[[Fukukyu Tomioka Line|Fukukyu Tomioka]]',
    'Matsubara Electric Railway Senri Line': '[[Matsubara Electric Railway Senri Line|Matsubara Senri]]',
    'Okaden Okazaki Line': '[[Okaden Okazaki Line|Okaden Okazaki]]',
    'Okaden Toyohama Line': '[[Okaden Toyohama Line|Okaden Toyohama]]',
    'Tokuden Main Line': '[[Tokuden Main Line|Tokuden Main]]',
    'Tokuden Sakae Line': '[[Tokuden Sakae Line|Tokuden Sakae]]',
    'Tokuden Airport Express Line': '[[Tokuden Airport Express Line|Tokuden Airport Express]]',
    'Toukai Main Line': '[[Toukai Main Line|Toukai Main]]',
    'Sugitetsu Main Line': '[[Sugitetsu Main Line|Sugitetsu Main]]',
    'Fukuden Fukushima Airport Line': '[[Fukuden Fukushima Airport Line|Fukuden Fukushima Airport]]',
    # OR (no articles exist yet — leave as plain text)
}

# Wiki links for stations that exist
STATION_LINKS = {
    'Okami Chuo': '[[Okami Chuo Station|Okami Chūō]]',
    'Minami Okami': '[[Minami Okami Station|Minami Okami]]',
}

# Metro line code -> short name
metro_names = {'M':'Miyoshi','T':'Tozai','A':'Asahi','C':'Chuo','B':'Nanboku',
    'N':'Nagata','S':'Shitayanagi','I':'Imaichi','D':'Tedorigawa',
    'H':'Hitotsubashi','G':'Tokushige','K':'Tokuyama','P':'Port Town'}

# Build line info
or_lines, priv_lines, metro_lines = {}, {}, {}
for _, s in or_s.iterrows():
    n = norm(str(s.get('name_en','')).strip())
    ln = str(s.get('line_name','')).strip()
    if n and ln: or_lines.setdefault(n, set()).add(ln)
for _, s in priv.iterrows():
    n = norm(str(s.get('name_en','')).strip())
    ln = str(s.get('line_name','')).strip()
    if n and ln: priv_lines.setdefault(n, set()).add(ln)
for _, s in metro.iterrows():
    n = norm(str(s.get('name_en','')).strip())
    lc = str(s.get('line_code','')).strip()
    w = str(s.get('ward','')).strip()
    if n and lc:
        ml = metro_names.get(lc, lc)
        metro_lines.setdefault(n, {'lines':set(),'ward':w})['lines'].add(ml)

# OR ward
or_okami = or_s[or_s['municipality']=='Okami']
or_in_w = gpd.sjoin(or_okami, wards[['ward','geometry']].to_crs(or_okami.crs), how='left', predicate='within')
or_ward = {}
for _, row in or_in_w.iterrows():
    n = norm(str(row.get('name_en','')).strip())
    w = str(row.get('ward_right',row.get('ward',''))).strip()
    if n and w and w not in ('None','nan'): or_ward[n] = w

# Aggregate
stations = {}
name_map = {}
for _, row in r.iterrows():
    name = str(row.get('name','')).strip()
    if not name or name == 'None': continue
    nm = norm(name)
    if nm not in name_map: name_map[nm] = name
    dn = name_map[nm]
    sys_ = str(row.get('system','')).strip()
    daily = int(row.get('daily_ridership',0))
    if dn not in stations:
        stations[dn] = {'name':dn,'or':0,'metro':0,'private':0,'or_l':set(),'metro_l':set(),'priv_l':set()}
    if sys_ == 'OR':
        stations[dn]['or'] += daily
        stations[dn]['or_l'].update(or_lines.get(nm,or_lines.get(norm(dn),set())))
    elif sys_ == 'Metro':
        stations[dn]['metro'] += daily
        ml = metro_lines.get(nm) or metro_lines.get(norm(dn))
        if ml: stations[dn]['metro_l'].update(ml['lines'])
    elif sys_ == 'Private':
        stations[dn]['private'] += daily
        stations[dn]['priv_l'].update(priv_lines.get(nm,priv_lines.get(norm(dn),set())))

for s in stations.values():
    s['total'] = s['or']+s['metro']+s['private']
    s['annual_m'] = s['total']*365/1e6
    s['or_m'] = s['or']*365/1e6
    s['metro_m'] = s['metro']*365/1e6
    s['priv_m'] = s['private']*365/1e6
    nm = norm(s['name'])
    if nm in metro_lines: s['ward'] = metro_lines[nm]['ward']
    elif nm in or_ward: s['ward'] = or_ward[nm]
    else:
        pm = priv[priv['name_en']==s['name']]
        s['ward'] = str(pm.iloc[0].get('ward','')).strip() if len(pm)>0 else ''
    if not s['ward'] or s['ward']=='None': s['ward']=''

top = sorted(stations.values(), key=lambda x: x['total'], reverse=True)[:100]
okami_pop = int(prefs[prefs['Prefecture']=='Okami Metropolis'].iloc[0]['POPULATION'])

def link_line(lname):
    """Return wiki-linked version of a line name."""
    if lname in LINE_LINKS:
        return LINE_LINKS[lname]
    # Try without suffix
    for key, link in LINE_LINKS.items():
        if lname.startswith(key) or key.startswith(lname):
            return link
    return lname

def format_lines(s):
    """Format all lines with wiki links, grouped by system."""
    parts = []
    # Metro lines (linked)
    ml = sorted(s['metro_l'])
    if ml:
        ml_links = [link_line(l) for l in ml]
        parts.append(', '.join(ml_links))
    # OR lines (no articles yet, plain text)
    ol = sorted(s['or_l'])
    if ol:
        ol_short = [l.replace('OR ','') for l in ol]
        parts.append(', '.join(ol_short))
    # Private lines (linked)
    pl = sorted(s['priv_l'])
    if pl:
        pl_links = [link_line(l) for l in pl]
        parts.append(', '.join(pl_links))
    return ', '.join(parts) if parts else '—'

# Generate wiki
wiki = f"""{{{{Short description|Busiest railway stations in Okami, Okaiken}}}}
'''This is a list of the busiest [[railway station]]s in [[Okami]], the capital of [[Okaiken]], ranked by total annual passenger entries across all operators. The 100 busiest stations are listed below.

Unlike many major cities, Okami's railway system is not operated by a single entity. The figures below combine data from all three categories of operators—[[Okaiken Railways|OR Harujima]], [[Okami Metro]], and private railways—to show the total passenger volume at each station. Where multiple operators serve the same station complex, their figures are combined. Transfers between operators within the same station complex are counted separately by each operator and are not deducted.

The busiest station in Okami is [[Okami Chuo Station|Okami Chūō]], which handles approximately {top[0]['total']:,} combined daily passengers across OR, Metro, and private railway platforms. This makes it the busiest station in Okaiken and one of the busiest in Adonia. For comparison, [[Shinjuku Station]] in [[Tokyo]]—the busiest railway station in the world—handles approximately 3.19 million daily passengers; Okami Chūō handles roughly 43% of that volume, serving a metropolitan region of approximately {okami_pop:,} residents in [[Okami Metropolis]] prefecture.

==List==

The following table lists the 100 busiest railway stations in the [[Okami|Greater Okami Metropolitan Area]]. Figures are FY2025 estimates based on ridership modelling.

{{| class="wikitable sortable" style="margin:auto; text-align:right;"
|-
! rowspan="2" | Rank
! rowspan="2" style="text-align:left;" | Station
! rowspan="2" style="text-align:left;" | Ward
! rowspan="2" style="text-align:left;" | Operator(s)
! rowspan="2" style="text-align:left;" | Lines served
! rowspan="2" | Annual<br>passengers<br>(millions)
! rowspan="2" | Daily<br>passengers
! colspan="3" style="text-align:center;" | Breakdown (millions per year)
|-
! [[Okami Metro|Metro]]
! [[Okaiken Railways|OR]]
! Private
|-
"""

for i, s in enumerate(top, 1):
    ops = []
    if s['or']>0: ops.append("OR")
    if s['metro']>0: ops.append("Metro")
    if s['private']>0: ops.append("Private")
    lines_str = format_lines(s)
    ward = s['ward'] if s['ward'] and s['ward']!='None' else "—"
    name_display = STATION_LINKS.get(s['name'], f"'''{s['name']}'''")
    metro_v = f"{s['metro_m']:.1f}" if s['metro']>0 else "—"
    or_v = f"{s['or_m']:.1f}" if s['or']>0 else "—"
    priv_v = f"{s['priv_m']:.1f}" if s['private']>0 else "—"
    wiki += f"|-\n| {i}\n| style=\"text-align:left;\" | {name_display}\n"
    wiki += f"| style=\"text-align:left;\" | {ward}\n| style=\"text-align:left;\" | {', '.join(ops)}\n"
    wiki += f"| style=\"text-align:left;\" | {lines_str}\n| {s['annual_m']:.1f}\n| {s['total']:,}\n"
    wiki += f"| {metro_v}\n| {or_v}\n| {priv_v}\n"

wiki += """|}

==Notes==
* Figures represent FY2025 estimated ridership. "Annual passengers" is calculated as daily ridership × 365.
* Where multiple operators serve the same station complex (e.g., [[Okami Chuo Station|Okami Chūō]] is served by OR, Metro, and private railways), their figures are combined into a single entry.
* Transfers between operators within the same station complex are counted separately by each operator and are not deducted from the totals.
* "[[Okaiken Railways|OR]]" includes all OR conventional line services. [[Shinkansen]] passengers are not included in the OR column.
* "Private" includes all 14 private railway operators serving the Okami metropolitan area.
* Only the 100 busiest stations are listed. Many smaller stations serve fewer than 30 million annual passengers.

==See also==
* [[Urban transport in Okami]]
* [[Okami Metro]]
* [[Okaiken Railways]]
* [[List of Okami Metro stations]]
* [[List of busiest railway stations in Adonia]]

==References==
{{reflist}}

{{Transport in Okaiken}}

[[Category:Rail transport in Okami| ]]
[[Category:Lists of railway stations in Okaiken|Okami]]
[[Category:Transport in Okami| ]]
"""

out = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\List of busiest stations in Okami.mediawiki'
with open(out, 'w', encoding='utf-8') as f:
    f.write(wiki)

# Push
UA = "Takeru-Sync/1.0 (Letta Code auto-sync; contact: carl.sotomil42@gmail.com)"
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json','r') as f:
    cfg = json.load(f)
S2 = requests.Session()
S2.headers.update({"User-Agent":UA})
rt = S2.get(cfg['wiki']['url'], params={"action":"query","meta":"tokens","type":"login","format":"json"})
lt = rt.json()['query']['tokens']['logintoken']
S2.post(cfg['wiki']['url'], data={"action":"login","format":"json","lgname":cfg['wiki']['bot_username'],"lgpassword":cfg['wiki']['bot_password'],"lgtoken":lt})
et = S2.get(cfg['wiki']['url'], params={"action":"query","meta":"tokens","format":"json"}).json()['query']['tokens']['csrftoken']
res = S2.post(cfg['wiki']['url'], data={"action":"edit","format":"json","title":"List of busiest stations in Okami","text":wiki,"token":et,"summary":"Add wiki links to line names, fix line matching for all 100 stations","bot":True}).json()
if 'edit' in res and res['edit'].get('result')=='Success':
    print(f"Pushed: rev {res['edit'].get('newrevid')}")
else:
    print(f"Failed: {json.dumps(res,indent=2)}")

# Print sample for verification
print("\nSample rows:")
for i, s in enumerate(top[:5], 1):
    print(f"  {i}. {s['name']}: {format_lines(s)}")
