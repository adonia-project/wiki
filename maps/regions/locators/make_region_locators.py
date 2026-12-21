# make_region_locators.py - per-region locator maps for the 8 Okaiken regions.
# Style: national prefectures in neutral grey, region's prefectures in the
# canon region color (matches "Regions of Okaiken.svg" palette), flat fills,
# no text, transparent background. PNG (300dpi) + SVG per region.
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MAP_DATA = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data"
OUT = r"B:\02_GIT CONNECTED\wiki\maps\regions\locators"

REGION_PREFS = {
 "Tokami": ["Okami Metropolis","Miyagi","Fukushima","Tokuyama","Akita","Iwate","Yamagata","Yonezawa"],
 "Urakawa": ["Okazaki","Hirogawa","Kofu","Ishiwara"],
 "Ishijima": ["Aizawa","Ogasawara","Gunma","Shiga","Tochigi","Ishijima","Ehime","Noto","Haruno","Shimabara","Kiso","Tachibara","Suzuka"],
 "Miseto": ["Toyozawa Metropolis","Mito","Ise","Mie","Seto"],
 "Soma": ["Saitama","Kochi"],
 "Nakayagikoshu": ["Kurosaki","Nagayama","Obama","Kagami"],
 "Sanzu": ["Okayama","Tosa","Naruto","Shiogami"],
 "Nankai": ["Nagato","Sakai","Mizuno","Uruwa","Mutsu","Aomori","Oita","Kii"],
}
COLORS = {
 "Tokami": "#c0e0d0", "Urakawa": "#d0f0c0", "Ishijima": "#c0d0f0",
 "Miseto": "#f0e0c0", "Soma": "#d0c0f0", "Nakayagikoshu": "#f0d0c0",
 "Sanzu": "#f0c8e0", "Nankai": "#8c9094",
}
GREY = "#dfe2e4"      # non-highlighted prefectures
EDGE = "#8a8f93"       # prefecture borders
EDGE_HI = "#4d4d4d"    # highlighted region border

g = gpd.read_file(MAP_DATA + r"\Okaiken Prefectures 20260608.shp")
g = g.set_crs(epsg=3857, allow_override=True)  # misdeclared Web-Mercator meters

def norm(s):
    return s.replace(" Prefecture", "").replace(" Metropolis", "").strip()

g["match"] = g["Prefecture"].map(norm)
allnames = set(g["match"])
for reg, prefs in REGION_PREFS.items():
    missing = [p for p in prefs if p.replace(" Prefecture","").replace(" Metropolis","") not in allnames]
    if missing:
        print("UNMATCHED for", reg, missing); sys.exit(1)

for reg, prefs in REGION_PREFS.items():
    hi = set(p.replace(" Prefecture","").replace(" Metropolis","") for p in prefs)
    fig, ax = plt.subplots(figsize=(10, 12))
    # base layer: everything neutral grey
    g.plot(ax=ax, color=GREY, edgecolor=EDGE, linewidth=0.35)
    # highlight layer: region prefectures in canon color
    gh = g[g["match"].isin(hi)]
    gh.plot(ax=ax, color=COLORS[reg], edgecolor=EDGE_HI, linewidth=0.6)
    ax.set_axis_off()
    fig.savefig(os.path.join(OUT, f"Location of {reg} region.svg"), transparent=True, bbox_inches="tight", pad_inches=0)
    fig.savefig(os.path.join(OUT, f"Location of {reg} region.png"), transparent=True, bbox_inches="tight", pad_inches=0, dpi=300)
    plt.close(fig)
    print(f"{reg}: locator written ({len(prefs)} prefs highlighted)")
print("done")
