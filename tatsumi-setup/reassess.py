import geopandas as gpd, sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_s = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations')
metro_s = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
priv_s = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

all_s = []
for _, r in or_s.iterrows():
    all_s.append({'name': str(r.get('name_en','')).strip(), 'line': str(r.get('line_name','')).strip(), 'sys': 'OR', 'geom': r.geometry})
for _, r in metro_s.iterrows():
    n = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(r.get('name_en','')).strip())
    all_s.append({'name': n, 'line': str(r.get('line_code','')).strip(), 'sys': 'Metro', 'geom': r.geometry})
for _, r in priv_s.iterrows():
    all_s.append({'name': str(r.get('name_en','')).strip(), 'line': str(r.get('line_name','')).strip(), 'sys': 'Private', 'geom': r.geometry})

def dk(p1, p2):
    dx = (p1.x-p2.x)*106.5; dy = (p1.y-p2.y)*111.0
    return math.sqrt(dx*dx+dy*dy)

SUF = ['-shi','-cho','-machi','-hara','-no','-sawa','-gawa','-yama','-higashi','-kita','-minami','-nishi','-ko']
def get_base(n):
    for s in SUF:
        if n.endswith(s): return n[:-len(s)]
    if n.startswith('Hon-'): return n[4:]
    return n

groups = defaultdict(list)
for s in all_s:
    b = get_base(s['name'])
    if b and len(b) >= 3:
        groups[b].append(s)

print('=== SCATTERED NAME GROUPS (spread > 15km) ===\n')
for bname, grp in sorted(groups.items(), key=lambda x: -len(x[1])):
    if len(grp) < 2:
        continue
    md = 0
    for i in range(len(grp)):
        for j in range(i+1, len(grp)):
            d = dk(grp[i]['geom'], grp[j]['geom'])
            if d > md:
                md = d
    if md > 15:
        print(f'{bname} ({len(grp)} stations, {md:.1f}km spread):')
        for s in sorted(grp, key=lambda x: dk(x['geom'], grp[0]['geom'])):
            print(f'  {s["name"]:<25s} {s["sys"]:>7s} {s["line"][:40]}')
        print()
