# -*- coding: utf-8 -*-
import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Highways of Okaiken.gpkg'
seg = gpd.read_file(p, layer='expressway_segments')

print('=== shinkansen_colocated on major crossings ===')
for rn in ('O-1', 'O-5'):
    s = seg[seg['route_no'].astype(str).str.strip() == rn]
    sc = s[s['shinkansen_colocated'].astype(str).str.lower().isin(('true', '1', 'yes'))]
    for _, r in sc.sort_values('chain_seq').iterrows():
        print(f"{rn} seq {r['chain_seq']} | {r['structure_type']} | {r['structure_name']} | {r['length_km']} km")

print()
print('=== O-1 crossing totals (Hirogawa->Naruto-Shoto Portal) ===')
o1 = seg[seg['route_no'].astype(str).str.strip() == 'O-1']
hn = o1[o1['structure_name'].astype(str).str.contains('Harujima-Naruto|Hirogawa Shinkansen Portal Tunnel|Otoyo JCT', na=False)]
print('Harujima-Naruto system total:', round(hn['length_km'].sum(), 2), 'km over', len(hn), 'segments')
ss = o1[o1['structure_name'].astype(str).str.contains('Seto-Suzuka', na=False)]
print('Seto-Suzuka system total:', round(ss['length_km'].sum(), 2), 'km over', len(ss), 'segments')

print()
print('=== O-5 full route summary (name, km) ===')
o5 = seg[seg['route_no'].astype(str).str.strip() == 'O-5'].sort_values('chain_seq')
print('O-5 total length:', round(o5['length_km'].sum(), 1), 'km,', len(o5), 'segments')
print('O-5 structure mix:', o5['structure_type'].value_counts().to_dict())

print()
print('=== Which routes serve Seto-Suzuka West/East Portal nodes? ===')
nodes = gpd.read_file(p, layer='expressway_nodes')
for _, r in nodes.iterrows():
    n = str(r['node_name'])
    if 'Seto-Suzuka' in n or 'Shinkansen Portal' in n or 'Naruto-Shoto' in n or 'Suzuka Island' in n or 'Tajima Shinkansen' in n:
        print(f"{n} | type={r['node_type']} | routes={r['routes_served']} | iso={r['prefecture_iso']}")
