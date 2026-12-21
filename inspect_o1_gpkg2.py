# -*- coding: utf-8 -*-
import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Highways of Okaiken.gpkg'
seg = gpd.read_file(p, layer='expressway_segments')

print('=== O-1 Seto-Suzuka crossing segments: co_routes ===')
o1 = seg[(seg['route_no'].astype(str).str.strip() == 'O-1')]
ss = o1[o1['structure_name'].astype(str).str.contains('Seto-Suzuka', na=False)]
for _, r in ss.iterrows():
    print(f"{r['chain_seq']} | {r['structure_type']} | {r['structure_name']} | co_routes={r['co_routes']} | {r['length_km']} km")

print()
print('=== O-5 segments with structure ===')
o5 = seg[(seg['route_no'].astype(str).str.strip() == 'O-5')].sort_values('chain_seq')
print('O-5 total segments:', len(o5))
for _, r in o5.iterrows():
    st = str(r['structure_type'])
    if any(k in st.lower() for k in ('tunnel', 'strait')):
        print(f"{r['chain_seq']} | {st} | {r['structure_name']} | {r['from_node']} -> {r['to_node']} | {r['length_km']} km | co={r['co_routes']}")

print()
print('=== Nodes layer: portal nodes ===')
nodes = gpd.read_file(p, layer='expressway_nodes')
pn = nodes[nodes['name'].astype(str).str.contains('Portal', na=False)] if 'name' in nodes.columns else None
if pn is not None:
    print('node cols:', [c for c in nodes.columns][:12])
    for _, r in pn.iterrows():
        print(f"{r.get('name')} | routes={r.get('route_no', r.get('routes', '?'))}")
