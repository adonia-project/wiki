import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MAP_DATA = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data"
OUT = r"B:\02_GIT CONNECTED\wiki\maps\regions"

g = gpd.read_file(MAP_DATA + r"\Okaiken Prefectures 20260608.shp")
g = g.set_crs(epsg=3857, allow_override=True)

fig, ax = plt.subplots(figsize=(16, 18))
g.plot(ax=ax, color="#e8e8e8", edgecolor="#666666", linewidth=0.4)
for _, row in g.iterrows():
    c = row.geometry.representative_point()
    ax.annotate(f"{row['Prefecture']}\n({row['OBJECTID']})", (c.x, c.y),
                ha="center", fontsize=7, weight="bold")
ax.set_axis_off()
fig.savefig(OUT + r"\DEBUG_prefecture_names.png", bbox_inches="tight", dpi=150)
print("done")
