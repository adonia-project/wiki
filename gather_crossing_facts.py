# -*- coding: utf-8 -*-
"""Gather GPKG facts for all Phase 1 fixed-link articles -> crossing_facts.json"""
import geopandas as gpd, json, sys, io
sys.stdout.reconfigure(encoding='utf-8')
P = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Highways of Okaiken.gpkg'
seg = gpd.read_file(P, layer='expressway_segments')
nodes = gpd.read_file(P, layer='expressway_nodes')
seg['route_no'] = seg['route_no'].astype(str).str.strip()

print('network structure types:', seg['structure_type'].value_counts().to_dict())
print()

def summarize(label, df):
    if len(df) == 0:
        print(label, ': NO SEGMENTS')
        return None
    rec = {
        'segments': len(df),
        'total_km': round(df['length_km'].sum(), 3),
        'types': df['structure_type'].value_counts().to_dict(),
        'routes': sorted(df['route_no'].unique().tolist()),
        'aadt': df['aadt_est'].dropna().unique().tolist()[:5],
        'shinkansen': df['shinkansen_colocated'].astype(str).str.lower().isin(('true','1','yes')).any(),
        'lanes': df['lanes'].dropna().unique().tolist()[:4],
        'status': df['status'].value_counts().to_dict(),
        'centroid': [round(df.geometry.union_all().centroid.x, 3), round(df.geometry.union_all().centroid.y, 3)],
        'names': df['structure_name'].dropna().unique().tolist(),
        'prefectures': df['prefectures_crossed'].dropna().unique().tolist()[:4],
    }
    print(label, '->', rec['segments'], 'segs,', rec['total_km'], 'km, routes', rec['routes'], ', centroid', rec['centroid'])
    return rec

facts = {}
o1 = seg[seg['route_no'] == 'O-1']; o5 = seg[seg['route_no'] == 'O-5']; o51 = seg[seg['route_no'] == 'O-51']
k2 = seg[seg['route_no'] == 'K-2']; o4 = seg[seg['route_no'] == 'O-4']

facts['naruto'] = summarize('Harujima-Naruto (O-1 1985)', o1[o1['structure_name'].astype(str).str.contains('Harujima-Naruto|Hirogawa Shinkansen Portal Tunnel|Otoyo JCT')])
facts['sanzu_kochi'] = summarize('Sanzu-Kochi Link (O-1 1988)', o1[o1['structure_name'].astype(str).str.contains('Sanzu-Kochi')])
facts['suzuka_kaikyo'] = summarize('Suzuka Kaikyo (O-5 1991)', o5[o5['structure_name'].astype(str).str.contains('Suzuka Kaikyo|Suzuka Island Crossing|Urayasu|Takagi PA Tunnel')])
facts['tosa'] = summarize('Tosa Kaikyo (O-51 1989)', o51[o51['structure_name'].astype(str).str.contains('Tosa|Kaikyo')])
facts['aqualine'] = summarize('Okami Bay Aqua-Line (K-2)', k2[k2['structure_name'].astype(str).str.contains('Aqua|Masaki|Kaisaki|Tunnel|Strait', na=False)])
print('  K-2 all structure names:', k2['structure_name'].dropna().unique().tolist())
facts['minatojima'] = summarize('Minatojima (O-5 1997)', o5[o5['structure_name'].astype(str).str.contains('Minatojima')])
facts['shiogami_system'] = summarize('Shiogami Bridge System (O-4 east)', o4[o4['structure_name'].astype(str).str.contains('Shiogami|Manabe|Oshima|Kesennuma', na=False)])
print('  O-4 east structure names:', o4[o4['chain_seq'] > 100]['structure_name'].dropna().unique().tolist())
facts['harujima_shiogami'] = summarize('Harujima-Shiogami UC (O-4 gap)', o4[o4['status'].astype(str).str.contains('Planned')])

# nodes of interest
node_names = ['Hirogawa Shinkansen Portal', 'Naruto-Shoto Portal', 'Sanzu-Kochi West Portal', 'Sanzu-Kochi East Portal',
              'Suzuka Island Crossing', 'Tajima Shinkansen Tie-In', 'Kaisaki', 'Shiogamishima', 'Shiogami Bridgehead']
nn = []
for _, r in nodes.iterrows():
    n = str(r['node_name'])
    if any(t in n for t in node_names):
        nn.append({'name': n, 'type': r['node_type'], 'routes': r['routes_served'], 'iso': r['prefecture_iso'],
                   'muni': r['municipality'], 'coord': [round(r.geometry.x, 3), round(r.geometry.y, 3)]})
facts['nodes'] = nn
print()
for x in nn:
    print('  node:', x['name'], '|', x['type'], '|', x['routes'], '|', x['coord'])

# network-wide strait bridges + tunnels for the List article
majors = seg[seg['structure_type'].isin(['Strait Bridge'])]
print()
print('network strait bridge segments:', len(majors), 'total km:', round(majors['length_km'].sum(), 1))
by_name = majors.groupby(majors['structure_name'].astype(str)).agg(
    km=('length_km', 'sum'), routes=('route_no', lambda s: ','.join(sorted(set(s)))),
    status=('status', 'first')).reset_index()
facts['strait_bridges_by_name'] = by_name.sort_values('km', ascending=False).to_dict('records')
print('unique strait bridge names:', len(by_name))

with io.open(r'B:\02_GIT CONNECTED\wiki\crossing_facts.json', 'w', encoding='utf-8') as f:
    json.dump(facts, f, indent=1, ensure_ascii=False, default=str)
print('\nwritten: crossing_facts.json')
