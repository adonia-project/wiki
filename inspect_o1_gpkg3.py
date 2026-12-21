# -*- coding: utf-8 -*-
import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Highways of Okaiken.gpkg'
seg = gpd.read_file(p, layer='expressway_segments')
nodes = gpd.read_file(p, layer='expressway_nodes')
print('node cols:', list(nodes.columns))

targets = ['Seto-Suzuka West Portal', 'Seto-Suzuka East Portal',
           'Hirogawa Shinkansen Portal', 'Naruto-Shoto Portal',
           'Kamiyama', 'Sakurae']
namecol = 'name' if 'name' in nodes.columns else nodes.columns[1]
for _, r in nodes.iterrows():
    n = str(r[namecol])
    if any(t in n for t in targets):
        c = r.geometry
        print(f"{n} @ ({c.x:.3f}, {c.y:.3f})")

print()
print('=== Crossing segment centroids ===')
for rn, pat in [('O-1', 'Seto-Suzuka'), ('O-1', 'Harujima-Naruto'), ('O-1', 'Hirogawa Shinkansen Portal Tunnel'), ('O-5', 'Suzuka Kaikyo'), ('O-5', 'Suzuka Island Crossing')]:
    s = seg[(seg['route_no'].astype(str).str.strip() == rn) & (seg['structure_name'].astype(str).str.contains(pat, na=False))]
    if len(s):
        c = s.geometry.unary_union.centroid
        tot = s['length_km'].sum()
        print(f"{rn} {pat}: centroid ({c.x:.3f}, {c.y:.3f}), total {tot:.2f} km, {len(s)} segments")
