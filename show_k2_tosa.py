# -*- coding: utf-8 -*-
import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
P = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Highways of Okaiken.gpkg'
seg = gpd.read_file(P, layer='expressway_segments')
seg['route_no'] = seg['route_no'].astype(str).str.strip()
k2 = seg[seg['route_no'] == 'K-2'].sort_values('chain_seq')
print('=== K-2 segments ===')
for _, r in k2.iterrows():
    print(f"{r['chain_seq']} | {r['structure_type']} | {r['structure_name']} | {r['from_node']} -> {r['to_node']} | {r['length_km']} km")
print()
o51 = seg[seg['route_no'] == 'O-51'].sort_values('chain_seq')
print('=== O-51 Tosa/Kaikyo segments ===')
for _, r in o51.iterrows():
    n = str(r['structure_name'])
    if 'Kaikyo' in n or 'Tosa' in n or 'Strait' in str(r['structure_type']):
        print(f"{r['chain_seq']} | {r['structure_type']} | {n} | {r['from_node']} -> {r['to_node']} | {r['length_km']} km")
print()
o4g = seg[(seg['route_no'] == 'O-4') & (seg['status'] == 'Planned')]
print('=== O-4 gap: named crossing structures ===')
for _, r in o4g.iterrows():
    n = str(r['structure_name'])
    if 'Strait Bridge' in n or 'Tunnel' in str(r['structure_type']) or 'Crossing' in n:
        print(f"{r['chain_seq']} | {r['structure_type']} | {n} | {r['length_km']} km")
