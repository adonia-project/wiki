import sys, io, math
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np

OUT = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Svaneti"

def star(cx, cy, r, rot=-90):
    pts = []
    for i in range(10):
        ang = math.radians(rot + i * 36)
        rad = r if i % 2 == 0 else r * 0.382
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return np.array(pts)

# FLAG preview
fig = plt.figure(figsize=(9, 6), dpi=100)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 900); ax.set_ylim(600, 0); ax.set_axis_off()
ax.add_patch(plt.Rectangle((0, 0), 900, 600, facecolor="#007A3D"))
cx, cy, R = 450, 250, 150
for i in range(9):
    ang = math.radians(180 + 22.5 * i)
    sx = cx + R * math.cos(ang)
    sy = cy + 40 + R * math.sin(ang) * 0.55
    ax.add_patch(plt.Polygon(star(sx, sy, 16), closed=True, facecolor="#F2C800"))
for i in range(3):
    ax.add_patch(plt.Polygon(star(cx - 60 + 60*i, cy + 40, 16), closed=True, facecolor="#F2C800"))
for adeg in (-115, -90, -65):
    a = math.radians(adeg)
    x2, y2 = cx + 150*math.cos(a), 470 + 150*math.sin(a)
    ax.plot([cx, x2], [470, y2], color="#F2C800", lw=10, solid_capstyle="butt")
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    hl = 26
    tri = np.array([[x2+dx*hl, y2+dy*hl], [x2+px*13, y2+py*13], [x2-px*13, y2-py*13]])
    ax.add_patch(plt.Polygon(tri, closed=True, facecolor="#F2C800"))
fig.savefig(OUT + r"\preview_flag.png")
print("flag preview saved")
