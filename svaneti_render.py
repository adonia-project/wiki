import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

base = r"B:\02_GIT CONNECTED\map\countries\Illypnia"
names = ["Svaneti", "Echia", "Varkana", "Kastruneto", "Ashakarra", "Meleto",
         "Pavia", "Aetolia", "Rutuli", "Sakalia", "Kotcija"]
colors = {"Svaneti": "#c0392b", "Echia": "#27ae60", "Varkana": "#8e44ad",
          "Kastruneto": "#d4ac0d", "Ashakarra": "#16a085"}

fig, ax = plt.subplots(figsize=(14, 10))
sv = None
for n in names:
    try:
        g = gpd.read_file(base + r"\Illypnia — {}\Illypnia — {}.gpkg".format(n, n))
        g = g.dissolve()
        c = colors.get(n, "#bdc3c7")
        g.plot(ax=ax, color=c, edgecolor="black", linewidth=0.6, alpha=0.85 if n in colors else 0.4)
        if n == "Svaneti":
            sv = g
        b = g.total_bounds
        ax.text((b[0]+b[2])/2, (b[1]+b[3])/2, n, fontsize=9, ha="center",
                fontweight="bold" if n in colors else "normal")
    except Exception as ex:
        print(n, "error", str(ex)[:60])

# zoom to Svaneti + margin
b = sv.total_bounds
mx, my = (b[2]-b[0])*0.6, (b[3]-b[1])*0.6
ax.set_xlim(b[0]-mx, b[2]+mx)
ax.set_ylim(b[1]-my, b[3]+my)
ax.set_title("Svaneti (red) and neighbors — Robinson projection")
ax.set_axis_off()
plt.tight_layout()
plt.savefig(r"B:\02_GIT CONNECTED\wiki\svaneti_region.png", dpi=110)
print("saved")

# coastline check: perimeter vs shared borders
svd = sv.geometry.iloc[0]
perim = svd.length
shared = 0
for n in ["Echia", "Varkana", "Kastruneto", "Ashakarra"]:
    g = gpd.read_file(base + r"\Illypnia — {}\Illypnia — {}.gpkg".format(n, n)).dissolve()
    inter = svd.boundary.intersection(g.geometry.iloc[0].boundary).length
    shared += inter
    print("shared with {:12s}: {:,.0f} km".format(n, inter/1000))
print("total perimeter: {:,.0f} km".format(perim/1000))
print("unshared (coast?): {:,.0f} km".format((perim-shared)/1000))
