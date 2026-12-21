# -*- coding: utf-8 -*-
import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Highways of Okaiken.gpkg'
seg = gpd.read_file(p, layer='expressway_segments')
o1 = seg[seg['route_no'].astype(str).str.strip() == 'O-1'].sort_values('chain_seq')
print('O-1 segments:', len(o1))
print('structure types:', o1['structure_type'].value_counts().to_dict())
print()
cols = ['chain_seq', 'structure_type', 'structure_name', 'from_node', 'to_node', 'length_km', 'status']
for _, r in o1.iterrows():
    st = str(r['structure_type'])
    if any(k in st.lower() for k in ('tunnel', 'bridge', 'strait', 'undersea')):
        print(' | '.join(str(r[c]) for c in cols))
