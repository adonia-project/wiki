import sys
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd
from shapely.geometry import Point, Polygon
import pyproj

WATER = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/06_OKAMI DETAILS/Water Area Detail.gpkg'
HW = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/Highways of Okaiken.gpkg'
ORF = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/Train Line Names/OR Railways/Okami City Netwrok.gpkg'
ROADS = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/06_OKAMI DETAILS/Okami Roads.gpkg'
CRS_MET = 'EPSG:32757'

NODE_LL = (158.2291607661491, -16.738541021341423)
pt_ll = Point(*NODE_LL)
pt = gpd.GeoSeries([pt_ll], crs='EPSG:4326').to_crs(CRS_MET).iloc[0]
OX, OY = pt.x, pt.y

# working area
bnd_ll = [(-16.7376963, 158.2292487), (-16.7393921, 158.2274325), (-16.7398991, 158.2275299),
          (-16.7405052, 158.2326153), (-16.7394096, 158.2324941)]
bnd = gpd.GeoSeries([Point(lon, lat) for lat, lon in bnd_ll], crs='EPSG:4326').to_crs(CRS_MET)
print('WORKING AREA (local metric, origin=node):')
bpts = []
for p in bnd:
    bpts.append((p.x - OX, p.y - OY))
    print(f'   ({p.x-OX:.0f}, {p.y-OY:.0f})')
area = Polygon(bpts)
print('area:', round(area.area / 10000, 2), 'ha, perimeter', round(area.exterior.length), 'm')

import pyogrio
print('\nWATER layers:', pyogrio.list_layers(WATER))
for lname, gtype in pyogrio.list_layers(WATER):
    g = gpd.read_file(WATER, layer=lname)
    print(' layer', lname, len(g), 'cols:', [c for c in g.columns if c != 'geometry'])
    gm = g.to_crs(CRS_MET)
    for i, r in gm.iterrows():
        if r.geometry is not None and r.geometry.distance(pt) < 1500:
            d = r.geometry.distance(pt)
            c = r.geometry.centroid
            near = r.geometry.distance(Point(pt.x, pt.y))
            inter = r.geometry.intersects(area)
            print(f'   feature: {[(k, v) for k, v in r.items() if k != "geometry" and v is not None][:6]}')
            print(f'      dist to node {d:.0f}m, centroid offset ({c.x-OX:.0f},{c.y-OY:.0f}), intersects working area: {inter}')
            if inter:
                ix = r.geometry.intersection(area)
                print(f'      -> overlap area with working area: {round(ix.area/10000,2)} ha')

# plot everything with the boundary
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.ops import unary_union

fig, ax = plt.subplots(figsize=(12, 12))
ax.add_patch(plt.Polygon(bpts, closed=True, fill=False, color='red', lw=3))
ax.annotate('WORKING AREA', (bpts[1][0], bpts[1][1]), color='red', fontsize=10, xytext=(5, 5), textcoords='offset points')

orl = gpd.read_file(ORF, layer='Okami City Netwrok').to_crs(CRS_MET)
for i, r in orl.iterrows():
    if r.geometry is not None and r.geometry.distance(pt) < 800:
        xs, ys = r.geometry.xy
        ax.plot(xs, ys, color='#B22222', lw=2.5)
        da = r.geometry.project(pt); p = r.geometry.interpolate(da)
        ax.annotate(r['Line Name'], (p.x, p.y), fontsize=8, color='#B22222')

roads = gpd.read_file(ROADS, layer='Okami Roads').to_crs(CRS_MET)
for i, r in roads.iterrows():
    if r.geometry is not None and r.geometry.distance(pt) < 500:
        w = 1.0 if r.roadwidth_m == 5 else (1.6 if r.roadwidth_m == 10 else 2.4)
        xs, ys = r.geometry.xy
        ax.plot(xs, ys, color='0.55', lw=w, alpha=0.7)
        if r['name']:
            da = r.geometry.project(pt); p = r.geometry.interpolate(da)
            ax.annotate(r['name'], (p.x, p.y), fontsize=7, color='0.25')

for lname, _ in pyogrio.list_layers(WATER):
    gm = gpd.read_file(WATER, layer=lname).to_crs(CRS_MET)
    for i, r in gm.iterrows():
        if r.geometry is not None and r.geometry.distance(pt) < 800:
            if r.geometry.geom_type in ('Polygon', 'MultiPolygon'):
                geoms = [r.geometry] if r.geometry.geom_type == 'Polygon' else list(r.geometry.geoms)
                for gg in geoms:
                    xs, ys = gg.exterior.xy
                    ax.fill(xs, ys, color='#4aa3df', alpha=0.5)
                    ax.annotate(str([v for k, v in r.items() if k != 'geometry' and v is not None][:1]), gg.centroid.coords[0], fontsize=7, color='#1a6fb5')
            else:
                xs, ys = r.geometry.xy
                ax.plot(xs, ys, color='#4aa3df', lw=3, alpha=0.6)

segs = gpd.read_file(HW, layer='expressway_segments').to_crs(CRS_MET)
for i, r in segs.iterrows():
    if r.geometry is not None and r.geometry.distance(pt) < 700:
        xs, ys = r.geometry.xy
        ax.plot(xs, ys, color='#1f77b4', lw=4, alpha=0.9)
        if r.seg_id in ('SEG-1355', 'SEG-1356'):
            ax.annotate(r.seg_id, (r.geometry.interpolate(r.geometry.length/2).x, r.geometry.interpolate(r.geometry.length/2).y), fontsize=8, color='#1f77b4')

ax.plot(OX, OY, '*', ms=20, color='red')
ax.set_aspect('equal')
ax.grid(alpha=0.2)
ax.set_title('Working area + rails + roads + water')
plt.savefig(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\working_area.png', dpi=110, bbox_inches='tight')
print('\nplot saved')
