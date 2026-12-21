import sys, io, glob, math
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from pyproj import Transformer
import numpy as np

OUT = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Svaneti"

# ---------- 1. LOCATION GLOBE ----------
print("loading countries...")
files = glob.glob(r"B:\02_GIT CONNECTED\map\countries\*\*\*.gpkg")
world = []
for f in files:
    try:
        g = gpd.read_file(f)
        g = g.to_crs(4326)
        world.append(g[["geometry"]])
    except Exception:
        pass
world = gpd.GeoDataFrame(__import__("pandas").concat(world, ignore_index=True), crs=4326)

sv = gpd.read_file(r"B:\02_GIT CONNECTED\map\countries\Illypnia\Illypnia — Svaneti\Illypnia — Svaneti.gpkg")
# source CRS is World_Robinson (meters) -> convert to WGS84 lon/lat for ortho
world_ll = world.to_crs(4326)
sv_ll = sv.to_crs(4326)
c = sv_ll.geometry.centroid.iloc[0]
lon0, lat0 = c.x, c.y
print("center:", lon0, lat0)

R_EARTH = 6371000.0
from shapely.geometry import Point
# clip world to visible hemisphere: build 90-degree circle in aeqd centered on globe center
aeqd = "+proj=aeqd +lat_0={} +lon_0={} +datum=WGS84 +units=m +no_defs".format(lat0, lon0)
center_ae = gpd.GeoSeries([Point(lon0, lat0)], crs=4326).to_crs(aeqd)
hemi = center_ae.buffer(math.pi/2 * R_EARTH, resolution=256).to_crs(4326).iloc[0]
world_ll = gpd.GeoDataFrame(world_ll, crs=4326)
world_ll["geometry"] = world_ll.geometry.make_valid()
clipped = []
for geom in world_ll.geometry:
    try:
        clipped.append(geom.intersection(hemi))
    except Exception:
        clipped.append(None)
world_ll["geometry"] = clipped
world_ll = world_ll[world_ll.geometry.notnull()]
world_ll = world_ll[~world_ll.geometry.is_empty]

ortho = "+proj=ortho +lat_0={} +lon_0={} +datum=WGS84 +units=m +no_defs".format(lat0, lon0)
world_o = world_ll.to_crs(ortho)
sv_o = sv_ll.to_crs(ortho)
# drop geometries that failed to project (NaN/inf from horizon straddlers)
def finite_ok(gdf):
    ok = []
    for g in gdf.geometry:
        try:
            b = g.bounds
            ok.append(all(np.isfinite(b)) and max(abs(b[0]), abs(b[1]), abs(b[2]), abs(b[3])) < 1.2 * R_EARTH and not g.is_empty)
        except Exception:
            ok.append(False)
    return gdf[ok]
world_o = finite_ok(world_o)

fig = plt.figure(figsize=(7.68, 7.68), dpi=75)
ax = fig.add_axes([0, 0, 1, 1])
R = R_EARTH
ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_axis_off()

# ocean
ax.add_patch(Circle((0, 0), R, facecolor="#f0f0f0", edgecolor="none", zorder=0))
# graticule
tr = Transformer.from_crs(4326, ortho, always_xy=True)
for lon in range(-180, 181, 15):
    lats = np.linspace(-90, 90, 361)
    xs, ys = tr.transform([lon]*361, lats)
    xs = np.array(xs); ys = np.array(ys)
    ok = (xs**2 + ys**2) <= R**2
    ax.plot(np.where(ok, xs, np.nan), np.where(ok, ys, np.nan), color="#ffffff", lw=0.4, zorder=1)
for lat in range(-75, 76, 15):
    lons = np.linspace(-180, 180, 721)
    xs, ys = tr.transform(lons, [lat]*721)
    xs = np.array(xs); ys = np.array(ys)
    ok = (xs**2 + ys**2) <= R**2
    ax.plot(np.where(ok, xs, np.nan), np.where(ok, ys, np.nan), color="#ffffff", lw=0.4, zorder=1)

# land
world_o.plot(ax=ax, color="#c8c8c8", edgecolor="#d3d6d9", linewidth=0.2, zorder=2)
# highlight
sv_o.plot(ax=ax, color="#3f8f4f", edgecolor="none", zorder=3)
# globe outline
ax.add_patch(Circle((0, 0), R, facecolor="none", edgecolor="#c6c6c6", lw=1, zorder=4))

fig.savefig(OUT + r"\Location of Svaneti.svg", format="svg")
fig.savefig(OUT + r"\preview_globe.png")
print("globe saved")

# ---------- 2. FLAG (Circassian-style: green, 12 gold stars arc, 3 crossed arrows) ----------
def star_points(cx, cy, r, rot=-90):
    pts = []
    for i in range(10):
        ang = math.radians(rot + i * 36)
        rad = r if i % 2 == 0 else r * 0.382
        pts.append("{:.2f},{:.2f}".format(cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return " ".join(pts)

def arrow(x, y, angle_deg, length=150, w=10):
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    x2, y2 = x + dx * length, y + dy * length
    # arrowhead at the end
    hl = 26
    px, py = -dy, dx
    head = "M {:.1f} {:.1f} L {:.1f} {:.1f} L {:.1f} {:.1f} Z".format(
        x2 + dx*hl, y2 + dy*hl,
        x2 + px*w*1.3, y2 + py*w*1.3,
        x2 - px*w*1.3, y2 - py*w*1.3)
    shaft = "M {:.1f} {:.1f} L {:.1f} {:.1f}".format(x, y, x2, y2)
    return '<path d="{}" stroke="#F2C800" stroke-width="{}" fill="none"/><path d="{}" fill="#F2C800"/>'.format(shaft, w, head)

W, H = 900, 600
parts = ['<rect width="{}" height="{}" fill="#007A3D"/>'.format(W, H)]
# arc of 9 stars + row of 3 (classic Circassian arrangement)
cx, cy, R = W/2, 250, 150
for i in range(9):
    ang = math.radians(180 + 22.5 * i)  # arc over the top
    sx = cx + R * math.cos(ang)
    sy = cy + 40 + R * math.sin(ang) * 0.55
    parts.append('<polygon points="{}" fill="#F2C800"/>'.format(star_points(sx, sy, 16)))
for i in range(3):
    parts.append('<polygon points="{}" fill="#F2C800"/>'.format(star_points(cx - 60 + 60*i, cy + 40, 16)))
# three crossed arrows pointing upward
parts.append(arrow(cx, 470, -115))
parts.append(arrow(cx, 470, -90))
parts.append(arrow(cx, 470, -65))
svg = '<svg xmlns="http://www.w3.org/2000/svg" width="{}" height="{}">{}</svg>'.format(W, H, "".join(parts))
open(OUT + r"\Flag of Svaneti.svg", "w").write(svg)
print("flag saved")

# ---------- 3. SEAL (PNG): green disc, gold tower, arrows, stars ----------
fig = plt.figure(figsize=(6, 6), dpi=100)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_axis_off()
ax.add_patch(Circle((0, 0), 0.98, facecolor="#007A3D", edgecolor="#F2C800", lw=4))
ax.add_patch(Circle((0, 0), 0.82, facecolor="none", edgecolor="#F2C800", lw=1.5))
# 12 stars in ring
for i in range(12):
    ang = math.radians(90 - i * 30)
    sx, sy = 0.9 * math.cos(ang), 0.9 * math.sin(ang)
    ax.add_patch(plt.Polygon(np.array([tuple(map(float, p.split(","))) for p in star_points(0, 0, 0.045).split()]) + [sx, sy],
                             closed=True, facecolor="#F2C800", edgecolor="none"))
# mountain outline behind tower (Mount Fiorio, wide and low)
ax.add_patch(plt.Polygon(np.array([[-0.45, 0.18], [-0.18, 0.42], [0.02, 0.2], [0.2, 0.44], [0.45, 0.18]]),
                         closed=False, facecolor="none", edgecolor="#F2C800", lw=2.5, joinstyle="round"))
# tower (crenellated watchtower)
tx = [-0.15, 0.15, 0.12, -0.12]; ty = [-0.42, -0.42, 0.18, 0.18]
ax.add_patch(plt.Polygon(np.column_stack([tx, ty]), closed=True, facecolor="#F2C800", edgecolor="none"))
for k in range(3):  # crenellations
    ax.add_patch(plt.Rectangle((-0.15 + k*0.1, 0.18), 0.066, 0.08, facecolor="#F2C800", edgecolor="none"))
# door + window
ax.add_patch(plt.Rectangle((-0.032, -0.42), 0.064, 0.15, facecolor="#007A3D", edgecolor="none"))
ax.add_patch(plt.Rectangle((-0.027, 0.0), 0.054, 0.08, facecolor="#007A3D", edgecolor="none"))
# two crossed arrows below the tower, heads pointing up and outward
def seal_arrow(x0, y0, x1, y1):
    ax.plot([x0, x1], [y0, y1], color="#F2C800", lw=4, solid_capstyle="round")
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy); dx, dy = dx/L, dy/L
    px, py = -dy, dx
    hl, hw = 0.09, 0.035
    tri = np.array([[x1 + dx*hl, y1 + dy*hl], [x1 + px*hw, y1 + py*hw], [x1 - px*hw, y1 - py*hw]])
    ax.add_patch(plt.Polygon(tri, closed=True, facecolor="#F2C800", edgecolor="none"))
seal_arrow(-0.28, -0.72, -0.06, -0.5)
seal_arrow(0.28, -0.72, 0.06, -0.5)
fig.savefig(OUT + r"\Seal of Svaneti.png", transparent=True)
print("seal saved")

# ---------- 4. COUNTRY DATA TEMPLATE ----------
tpl = """{{{{{1<noinclude>|country showdata</noinclude>}}}
| alias = Svaneti
| flag alias = Flag of Svaneti.svg
| size = {{{size|}}}
| name = {{{name|}}}
| altlink = {{{altlink|}}}
| variant = {{{variant|}}}
<noinclude>
| redir1 = SVA
| redir2 = SV
</noinclude>
}}"""
open(OUT + r"\Country data Svaneti.mediawiki", "w").write(tpl)
print("template saved")
