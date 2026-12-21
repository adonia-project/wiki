import geopandas as gpd
import sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
wiki_base = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data'

or_s = gpd.read_file(f'{base}\\OR Railways\\OR Stations v5b.gpkg', layer='OR Stations')
metro_s = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg')
priv_s = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')
muns = gpd.read_file(f'{wiki_base}\\municipality_borders\\OK-01.gpkg')

ISLAND_NAMES = {'Chichijima','Hahajima','Ioto','Nishinoshima','Minamitorishima',
                'Mukojima','Ototojima','Anijima','Meijima','Imotojima',
                'Minamijima','Okinotorishima'}
muns = muns[~muns['Name'].isin(ISLAND_NAMES)].copy()

wards = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI_WARDS.gpkg')

all_s = []
for _, r in or_s.iterrows():
    all_s.append({'name': str(r.get('name_en','')).strip(), 'line': str(r.get('line_name','')).strip(), 'sys': 'OR', 'geom': r.geometry, 'source': 'OR', 'idx': r.name})
for _, r in metro_s.iterrows():
    n = re.sub(r'\s*\([A-Z]{1,2}\)$', '', str(r.get('name_en','')).strip())
    all_s.append({'name': n, 'line': str(r.get('line_code','')).strip(), 'sys': 'Metro', 'geom': r.geometry, 'source': 'Metro', 'idx': r.name})
for _, r in priv_s.iterrows():
    all_s.append({'name': str(r.get('name_en','')).strip(), 'line': str(r.get('line_name','')).strip(), 'sys': 'Private', 'geom': r.geometry, 'source': 'Private', 'idx': r.name})

def dk(p1, p2):
    dx = (p1.x-p2.x)*106.5; dy = (p1.y-p2.y)*111.0
    return math.sqrt(dx*dx+dy*dy)

SUF = ['-shi','-cho','-machi','-hara','-no','-sawa','-gawa','-yama','-higashi','-kita','-minami','-nishi','-ko']
def get_base(n):
    for s in SUF:
        if n.endswith(s): return n[:-len(s)]
    if n.startswith('Hon-'): return n[4:]
    return n

def get_municipality(pt):
    for _, w in wards.iterrows():
        if w.geometry.contains(pt):
            return str(w.get('ward','')).strip()
    for _, m in muns.iterrows():
        if m.geometry.contains(pt):
            return str(m.get('Name','')).strip()
    return 'Unknown'

groups = defaultdict(list)
for s in all_s:
    b = get_base(s['name'])
    if b and len(b) >= 3:
        groups[b].append(s)

print('=' * 100)
print('SCATTERED NAME ASSESSMENT — with municipality check')
print('=' * 100)

for bname, grp in sorted(groups.items(), key=lambda x: -len(x[1])):
    if len(grp) < 2:
        continue
    md = 0
    for i in range(len(grp)):
        for j in range(i+1, len(grp)):
            d = dk(grp[i]['geom'], grp[j]['geom'])
            if d > md:
                md = d
    if md <= 15:
        continue

    # Check if all stations are in the same municipality
    munis = set()
    for s in grp:
        m = get_municipality(s['geom'])
        s['muni'] = m
        munis.add(m)
    
    same_muni = len(munis) == 1
    
    if same_muni:
        verdict = 'SAME MUNICIPALITY — keep'
    elif md > 40:
        verdict = 'RENAME outliers'
    else:
        verdict = 'BORDERLINE — check manually'
    
    print(f'\n{bname} ({len(grp)} stations, {md:.1f}km spread) — {verdict}')
    print(f'  Municipalities: {", ".join(sorted(munis))}')
    for s in sorted(grp, key=lambda x: dk(x['geom'], grp[0]['geom'])):
        d = dk(s['geom'], grp[0]['geom'])
        print(f'  {s["name"]:<25s} {s["sys"]:>7s} {s["line"][:35]:<35s} {s.get("muni","?"):<15s} ({d:.1f}km from first)')

# Summary
print('\n' + '=' * 100)
print('SUMMARY')
print('=' * 100)
print('\nGroups to KEEP (same municipality):')
for bname, grp in sorted(groups.items(), key=lambda x: -len(x[1])):
    if len(grp) < 2:
        continue
    md = 0
    for i in range(len(grp)):
        for j in range(i+1, len(grp)):
            d = dk(grp[i]['geom'], grp[j]['geom'])
            if d > md: md = d
    if md <= 15:
        continue
    munis = set()
    for s in grp:
        munis.add(get_municipality(s['geom']))
    if len(munis) == 1:
        print(f'  {bname}: {len(grp)} stations, {md:.1f}km, all in {munis.pop()}')

print('\nGroups to RENAME (>40km, different municipalities):')
rename_count = 0
for bname, grp in sorted(groups.items(), key=lambda x: -len(x[1])):
    if len(grp) < 2:
        continue
    md = 0
    for i in range(len(grp)):
        for j in range(i+1, len(grp)):
            d = dk(grp[i]['geom'], grp[j]['geom'])
            if d > md: md = d
    if md <= 15:
        continue
    munis = set()
    for s in grp:
        munis.add(get_municipality(s['geom']))
    if len(munis) > 1 and md > 40:
        # How many to rename? Keep the cluster with most stations
        muni_counts = defaultdict(int)
        for s in grp:
            muni_counts[get_municipality(s['geom'])] += 1
        keep_muni = max(muni_counts, key=muni_counts.get)
        to_rename = sum(1 for s in grp if get_municipality(s['geom']) != keep_muni)
        rename_count += to_rename
        print(f'  {bname}: {len(grp)} stations, {md:.1f}km, keep {muni_counts[keep_muni]} in {keep_muni}, rename {to_rename} outliers')

print(f'\n  Total stations to rename: {rename_count}')

print('\nBorderline (15-40km, different municipalities):')
for bname, grp in sorted(groups.items(), key=lambda x: -len(x[1])):
    if len(grp) < 2:
        continue
    md = 0
    for i in range(len(grp)):
        for j in range(i+1, len(grp)):
            d = dk(grp[i]['geom'], grp[j]['geom'])
            if d > md: md = d
    if md <= 15 or md > 40:
        continue
    munis = set()
    for s in grp:
        munis.add(get_municipality(s['geom']))
    if len(munis) > 1:
        print(f'  {bname}: {len(grp)} stations, {md:.1f}km, munis: {", ".join(sorted(munis))}')
