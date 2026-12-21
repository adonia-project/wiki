import sys
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd
import pandas as pd
import pyproj

pd.set_option('display.width', 260)
HW = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/Highways of Okaiken.gpkg'
g = gpd.read_file(HW, layer='junction_elements')
sk = g[g.jct_node_id.isna()]
print('null-jct features:', len(sk))
print(sk.drop(columns='geometry').to_string())

CRS = 'EPSG:32757'
tr = pyproj.Transformer.from_crs('EPSG:4326', CRS, always_xy=True)
OX, OY = tr.transform(158.2291607661491, -16.738541021341423)
for i, r in sk.iterrows():
    if r.geometry is None: continue
    cs = list(r.geometry.coords)
    print(f"--- fid {r['fid'] if 'fid' in sk.columns else i} / elem_id '{r['elem_id']}': {len(cs)} pts")
    for x, y, *z in cs:
        zx, zy = tr.transform(x, y)
        zz = f" z={z[0]:.1f}" if z else ""
        print(f"   ({zx-OX:8.1f}, {zy-OY:8.1f}){zz}")

# render sketch with context
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, box as sbox, LineString

fig, ax = plt.subplots(figsize=(13, 13))
BND_LL = [(158.2292487, -16.7376963), (158.2274325, -16.7393921), (158.2275299, -16.7398991),
          (158.2326153, -16.7405052), (158.2324941, -16.7394096)]
bnd = [(tr.transform(lon, lat)) for lon, lat in BND_LL]
poly = Polygon(bnd)
xs, ys = poly.exterior.xy
ax.plot(xs, ys, color='red', lw=2.5)
ax.annotate('WORKING AREA', (bnd[1][0], bnd[1][1]), color='red', fontsize=10, xytext=(8, 8), textcoords='offset points')

# K-3 mainlines (my leftovers)
for i, r in g[(g.jct_node_id == 'CAP_OK01')].iterrows():
    xs, ys = r.geometry.xy
    ax.plot(xs, ys, color='#1f77b4', lw=3)

# sketch features
for i, r in sk.iterrows():
    if r.geometry is None: continue
    xs, ys = r.geometry.xy
    ax.plot(xs, ys, color='magenta', lw=3)
    cs = list(r.geometry.coords)
    for j, c in enumerate([cs[0], cs[-1]]):
        zx, zy = tr.transform(c[0], c[1])
        ax.annotate(f'#{r["jct_name"]}{"ab"[j]}', (zx, zy), fontsize=8, color='magenta', xytext=(4, 4), textcoords='offset points')

# rails
ORF = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/Train Line Names/OR Railways/Okami City Netwrok.gpkg'
orl = gpd.read_file(ORF, layer='Okami City Netwrok').to_crs(CRS)
from shapely.geometry import Point
pt0 = Point(OX, OY)
for i, r in orl.iterrows():
    if r.geometry is not None and r.geometry.distance(pt0) < 0.005:
        xs, ys = r.geometry.xy
        ax.plot(xs, ys, color='#B22222', lw=2)

ROADS = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/06_OKAMI DETAILS/Okami Roads.gpkg'
roads = gpd.read_file(ROADS, layer='Okami Roads').to_crs(CRS)
for i, r in roads.iterrows():
    if r.geometry is not None and r.geometry.distance(pt0) < 700:
        xs, ys = r.geometry.xy
        ax.plot(xs, ys, color='0.6', lw=0.7 + (r.roadwidth_m or 5) / 10, alpha=0.8)
        if r['name'] and 'Dori' in str(r['name']):
            p = r.geometry.interpolate(r.geometry.project(pt0))
            ax.annotate(r['name'], (p.x, p.y), fontsize=6, color='0.25')

ax.set_aspect('equal')
ax.grid(alpha=0.2)
ax.set_title('Carl sketch (magenta) + mainlines + rails + working area')
plt.savefig(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\carl_sketch.png', dpi=115, bbox_inches='tight')
print('saved carl_sketch.png')
