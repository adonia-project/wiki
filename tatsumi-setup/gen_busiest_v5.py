import sys, json, re, requests
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# OR line codes, names, colors
OR_LINES = {
    'O': ('Main Line', '#E60012'),
    'L': ('Okami Loop Line', '#8BC34A'),
    'F': ('Fukushima Line', '#FF8C00'),
    'W': ('Iwashi Line', '#00ACEE'),
    'Y': ('Iyo Line', '#7B68EE'),
    'Q': ('Okazaki Line', '#DAA520'),
    'J': ('Yamagata Line', '#A0522D'),
    'E': ('Ishite Line', '#20B2AA'),
    'U': ('Kurose Line', '#483D8B'),
    'V': ('Minato Line', '#1E90FF'),
    'R': ('Nishi-Harujima Main Line', '#8B0000'),
    'X': ('Nishi-Harujima Main Line (Fukushima-Shinagawa)', '#B22222'),
    'Z': ('Okami-Tobu Line', '#87CEEB'),
    'B': ('Raisakura Line', '#FF69B4'),
    'D': ('Hazu Line', '#708090'),
    'FA': ('Fukushima Airport Line', '#B0C4DE'),
    'TA': ('Tokuyama Hirao Airport Line', '#9ACD32'),
    'TN': ('Tokuyama Line North Connector', '#2F4F4F'),
    'FC': ('Yonezawa-Fukushima Connector', '#CD5C5C'),
}

# Metro line codes, names, colors
METRO_COLORS = {
    'M': ('Miyoshi', '#9370DB', 'white'),
    'T': ('Tozai', '#f4a460', 'white'),
    'A': ('Asahi', '#32cd32', 'black'),
    'C': ('Chuo', '#009e60', 'white'),
    'B': ('Nanboku', '#4169E1', 'white'),
    'K': ('Tokuyama', '#910f91', 'white'),
    'N': ('Nagata', '#ff0099', 'white'),
    'I': ('Imaichi', '#d46f09', 'white'),
    'S': ('Shitayanagi', '#ffd700', 'black'),
    'D': ('Tedorigawa', '#663300', 'white'),
    'H': ('Hitotsubashi', '#dc143c', 'white'),
    'G': ('Tokushige', '#008080', 'white'),
    'P': ('Port Town', '#71a7d8', 'black'),
}

# Wiki links for lines that exist
LINE_LINKS = {
    'Miyoshi': '[[Miyoshi Line|Miyoshi]]', 'Tozai': '[[Tozai Line (Okami)|Tozai]]',
    'Asahi': '[[Asahi Line|Asahi]]', 'Chuo': '[[Chuo Line (Okami)|Chuo]]',
    'Nanboku': '[[Nanboku Line (Okami)|Nanboku]]',
    'Tokuyama': '[[Tokuyama Line (Okami Metro)|Tokuyama]]',
    'Nagata': '[[Nagata Line|Nagata]]', 'Imaichi': '[[Imaichi Line|Imaichi]]',
    'Shitayanagi': '[[Shitayanagi Line|Shitayanagi]]',
    'Tedorigawa': '[[Tedorigawa Line|Tedorigawa]]',
    'Hitotsubashi': '[[Hitotsubashi Line|Hitotsubashi]]',
    'Tokushige': '[[Tokushige Line|Tokushige]]',
    'Port Town': '[[Nanko Port Town Line|Port Town]]',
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
}

STATION_LINKS = {
    'Okami Chuo': '[[Okami Chuo Station|Okami Chūō]]',
    'Minami Okami': '[[Minami Okami Station|Minami Okami]]',
}

# ============================================================
# 1. CREATE SVG ROUNDELS
# ============================================================
def make_svg(code, color):
    fs = 16 if len(code) == 1 else 12
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 40 40">
  <circle cx="20" cy="20" r="18" fill="white" stroke="{color}" stroke-width="3"/>
  <text x="20" y="20" text-anchor="middle" dominant-baseline="central" font-family="Helvetica, Arial, sans-serif" font-size="{fs}" font-weight="bold" fill="black">{code}</text>
</svg>'''

# Map OR line names to codes for display
or_name_to_code = {}
for code, (name, color) in OR_LINES.items():
    or_name_to_code[name] = (code, color)

# ============================================================
# 2. UPLOAD SVGs TO WIKI
# ============================================================
UA = "Takeru-Sync/1.0 (Letta Code auto-sync; contact: carl.sotomil42@gmail.com)"
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    cfg = json.load(f)
wiki_url = cfg['wiki']['url']

S = requests.Session()
S.headers.update({"User-Agent": UA})
lt = S.get(wiki_url, params={"action":"query","meta":"tokens","type":"login","format":"json"}).json()['query']['tokens']['logintoken']
S.post(wiki_url, data={"action":"login","format":"json","lgname":cfg['wiki']['bot_username'],"lgpassword":cfg['wiki']['bot_password'],"lgtoken":lt})
et = S.get(wiki_url, params={"action":"query","meta":"tokens","format":"json"}).json()['query']['tokens']['csrftoken']

print("SVGs already uploaded, skipping...")
# for code, (name, color) in OR_LINES.items():
#     ...

# ============================================================
# 3. LOAD DATA AND BUILD ARTICLE
# ============================================================
r = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')
prefs = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Okaiken Prefectures 20260608.shp')

def norm(n):
    n = re.sub(r'\s*\([A-Z]+\)\s*','',n)
    return n.replace('-','').replace(' ','').replace('(','').replace(')','').lower()

metro_names = {k: v[0] for k, v in METRO_COLORS.items()}

or_lines_d, priv_lines_d, metro_lines_d = {}, {}, {}
for _, s in or_s.iterrows():
    n = norm(str(s.get('name_en','')).strip())
    ln = str(s.get('line_name','')).strip()
    if n and ln: or_lines_d.setdefault(n, set()).add(ln)
for _, s in priv.iterrows():
    n = norm(str(s.get('name_en','')).strip())
    ln = str(s.get('line_name','')).strip()
    if n and ln: priv_lines_d.setdefault(n, set()).add(ln)
for _, s in metro.iterrows():
    n = norm(str(s.get('name_en','')).strip())
    lc = str(s.get('line_code','')).strip()
    w = str(s.get('ward','')).strip()
    if n and lc:
        metro_lines_d.setdefault(n, {'lines':set(),'ward':w})['lines'].add(metro_names.get(lc, lc))

or_okami = or_s[or_s['municipality']=='Okami']
or_in_w = gpd.sjoin(or_okami, wards[['ward','geometry']].to_crs(or_okami.crs), how='left', predicate='within')
or_ward = {}
for _, row in or_in_w.iterrows():
    n = norm(str(row.get('name_en','')).strip())
    w = str(row.get('ward_right',row.get('ward',''))).strip()
    if n and w and w not in ('None','nan'): or_ward[n] = w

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
        stations[dn]['or_l'].update(or_lines_d.get(nm,or_lines_d.get(norm(dn),set())))
    elif sys_ == 'Metro':
        stations[dn]['metro'] += daily
        ml = metro_lines_d.get(nm) or metro_lines_d.get(norm(dn))
        if ml: stations[dn]['metro_l'].update(ml['lines'])
    elif sys_ == 'Private':
        stations[dn]['private'] += daily
        stations[dn]['priv_l'].update(priv_lines_d.get(nm,priv_lines_d.get(norm(dn),set())))

for s in stations.values():
    s['total'] = s['or']+s['metro']+s['private']
    s['annual_m'] = s['total']*365/1e6
    s['or_m'] = s['or']*365/1e6
    s['metro_m'] = s['metro']*365/1e6
    s['priv_m'] = s['private']*365/1e6
    nm = norm(s['name'])
    if nm in metro_lines_d: s['ward'] = metro_lines_d[nm]['ward']
    elif nm in or_ward: s['ward'] = or_ward[nm]
    else:
        pm = priv[priv['name_en']==s['name']]
        s['ward'] = str(pm.iloc[0].get('ward','')).strip() if len(pm)>0 else ''
    if not s['ward'] or s['ward']=='None': s['ward']=''

top = sorted(stations.values(), key=lambda x: x['total'], reverse=True)[:100]
okami_pop = int(prefs[prefs['Prefecture']=='Okami Metropolis'].iloc[0]['POPULATION'])

def metro_badge(code):
    name, color, txt = METRO_COLORS.get(code, (code, '#888', 'white'))
    return f'<span style="background:{color};color:{txt};padding:1px 5px;border-radius:3px;font-weight:bold;font-size:10px;">{code}</span>'

def link_line(lname):
    if lname in LINE_LINKS: return LINE_LINKS[lname]
    for key, link in LINE_LINKS.items():
        if lname.startswith(key) or key.startswith(lname): return link
    return lname

def format_lines(s):
    parts = []
    # Metro: badge + linked name
    ml = sorted(s['metro_l'])
    if ml:
        ml_parts = []
        for l in ml:
            # Find the code for this metro line name
            code = None
            for k, (n, c, t) in METRO_COLORS.items():
                if n == l: code = k; break
            if code:
                ml_parts.append(f'{metro_badge(code)} {link_line(l)}')
            else:
                ml_parts.append(link_line(l))
        parts.extend(ml_parts)
    # OR: roundel image + line name
    ol = sorted(s['or_l'])
    if ol:
        ol_parts = []
        for l in ol:
            short = l.replace('OR ','')
            code_info = or_name_to_code.get(short) or or_name_to_code.get(l)
            if code_info:
                code, color = code_info
                ol_parts.append(f'[[File:OR {code} line symbol.svg|18px]] {short}')
            else:
                ol_parts.append(short)
        parts.extend(ol_parts)
    # Private: linked name
    pl = sorted(s['priv_l'])
    if pl:
        pl_parts = [link_line(l) for l in pl]
        parts.extend(pl_parts)
    return '<br>'.join(parts) if parts else '—'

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

# Push article
res = S.post(wiki_url, data={"action":"edit","format":"json","title":"List of busiest stations in Okami","text":wiki,"token":et,"summary":"Add Metro line code badges with colors, OR roundel SVGs, wiki links for all lines","bot":True}).json()
if 'edit' in res and res['edit'].get('result')=='Success':
    print(f"\nArticle pushed: rev {res['edit'].get('newrevid')}")
else:
    print(f"\nPush failed: {json.dumps(res,indent=2)}")

print("\nSample rows:")
for i, s in enumerate(top[:3], 1):
    print(f"  {i}. {s['name']}: {format_lines(s)}")
