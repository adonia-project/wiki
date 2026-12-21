# build_regions.py — Canon region aggregation + region map for "Regions of Okaiken"
# Region scheme: user-confirmed canon 2026-10-08 (Sep-8 directive + reconciliation)
# Populations: raw 2025/2020 columns from "Prefectures of Okaiken" wiki table,
# RESCALED (user directive 2026-10-08) to live country infobox:
#   2025 census  = 89,608,133  (live Okaiken article)
#   2020 census  = 90,757,004  (published Prefectures table total, kept)
# Decline narrative preserved: 90.76M (2020) -> 89.61M (2025), -1.27% national.
import json
import csv
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MAP_DATA = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data"
OUT = r"B:\02_GIT CONNECTED\wiki\maps\regions"

# ISO, name, region, pop2025, pop2020, area_km2
CANON = [
    ("OK-01", "Okami Metropolis", "Tokami", 29473802, 29102115, 1292.27),
    ("OK-02", "Miyagi", "Tokami", 2301996, 2285779, 5123.01),
    ("OK-04", "Fukushima", "Tokami", 1825432, 1855100, 2978.00),
    ("OK-09", "Okazaki", "Urakawa", 1150888, 1148300, 2871.80),
    ("OK-11", "Yamagata", "Tokami", 1068027, 1085119, 2156.56),
    ("OK-12", "Yonezawa", "Tokami", 975221, 992330, 1764.54),
    ("OK-10", "Tokuyama", "Tokami", 1291437, 1288500, 2277.39),
    ("OK-05", "Hirogawa", "Urakawa", 812119, 825300, 2853.93),
    ("OK-08", "Kofu", "Urakawa", 803195, 815400, 2179.88),
    ("OK-07", "Iwate", "Tokami", 1210534, 1229432, 6319.52),
    ("OK-03", "Akita", "Tokami", 1354000, 1351200, 3765.58),
    ("OK-06", "Ishiwara", "Urakawa", 1002540, 1010220, 6373.10),
    ("OK-13", "Aizawa", "Ishijima", 3122641, 3095118, 5182.33),
    ("OK-20", "Ogasawara", "Ishijima", 1019877, 1038200, 706.93),
    ("OK-15", "Gunma", "Ishijima", 1939110, 1955300, 2527.50),
    ("OK-21", "Shiga", "Ishijima", 1413610, 1410200, 1746.18),
    ("OK-24", "Tochigi", "Ishijima", 1933146, 1950800, 2079.41),
    ("OK-17", "Ishijima", "Ishijima", 1315901, 1322400, 2688.75),
    ("OK-14", "Ehime", "Ishijima", 1334841, 1355200, 3437.63),
    ("OK-19", "Noto", "Ishijima", 1132522, 1141300, 2011.45),
    ("OK-16", "Haruno", "Ishijima", 1420119, 1431900, 4327.15),
    ("OK-22", "Shimabara", "Ishijima", 1322198, 1348100, 3758.48),
    ("OK-18", "Kiso", "Ishijima", 941021, 955200, 3596.12),
    ("OK-23", "Tachibara", "Ishijima", 998421, 1012300, 3553.63),
    ("OK-32", "Suzuka", "Ishijima", 1211458, 1220500, 6457.08),
    ("OK-25", "Toyozawa Metropolis", "Miseto", 8430000, 8321500, 882.15),
    ("OK-26", "Mito", "Miseto", 2912445, 2900100, 4064.05),
    ("OK-30", "Ise", "Miseto", 1770114, 1765200, 5225.20),
    ("OK-34", "Mie", "Miseto", 1033184, 1041200, 1972.68),
    ("OK-27", "Seto", "Miseto", 2644113, 2630800, 5349.38),
    ("OK-28", "Saitama", "Soma", 2463518, 2450300, 5042.23),
    ("OK-29", "Kochi", "Soma", 1929440, 1921800, 6723.70),
    ("OK-35", "Kurosaki", "Nakayagikoshu", 1120477, 1129800, 2722.32),
    ("OK-36", "Nagayama", "Nakayagikoshu", 1021558, 1035100, 5830.51),
    ("OK-40", "Obama", "Nakayagikoshu", 821564, 835600, 5593.73),
    ("OK-41", "Kagami", "Nakayagikoshu", 755291, 769100, 11312.30),
    ("OK-31", "Okayama", "Sanzu", 1888432, 1891100, 3927.08),
    ("OK-33", "Tosa", "Sanzu", 1012876, 1025900, 1764.13),
    ("OK-37", "Naruto", "Sanzu", 945211, 958400, 2595.06),
    ("OK-38", "Shiogami", "Sanzu", 694335, 710100, 4157.85),
    ("OK-39", "Nagato", "Nankai", 966104, 988200, 4922.08),
    ("OK-42", "Sakai", "Nankai", 885221, 902300, 1611.83),
    ("OK-43", "Mizuno", "Nankai", 630000, 647500, 8857.76),
    ("OK-44", "Uruwa", "Nankai", 615000, 633200, 3949.61),
    ("OK-45", "Mutsu", "Nankai", 590200, 609900, 9532.42),
    ("OK-46", "Aomori", "Nankai", 550100, 570500, 10568.60),
    ("OK-47", "Oita", "Nankai", 510500, 529800, 2413.18),
    ("OK-48", "Kii", "Nankai", 480112, 505000, 9175.97),
]

ISLAND = {
    "Tokami": "Harujima", "Urakawa": "Harujima",
    "Ishijima": "Ishijima",
    "Miseto": "Yagikoshu", "Soma": "Yagikoshu", "Nakayagikoshu": "Yagikoshu",
    "Sanzu": "Yagikoshu (Sanzu)", "Nankai": "Yagikoshu",
}

# Palette extends the existing wiki-table pastels; Nakayagikoshu inherits old
# Suzuka-region color (region dissolved), Okami gets a distinct salmon.
COLORS = {
    "Tokami": "#c0e0d0",
    "Urakawa": "#d0f0c0",
    "Ishijima": "#c0d0f0",
    "Miseto": "#f0e0c0",
    "Soma": "#d0c0f0",
    "Nakayagikoshu": "#f0d0c0",
    "Sanzu": "#f0c8e0",
    "Nankai": "#d0d0d0",
}
REGION_ORDER = ["Tokami", "Urakawa", "Ishijima", "Miseto", "Soma",
                "Nakayagikoshu", "Sanzu", "Nankai"]

KANJI = {
    "Tokami": "都見", "Urakawa": "浦川", "Ishijima": "石島",
    "Miseto": "三瀬戸", "Soma": "相馬", "Nakayagikoshu": "中八木甲州",
    "Sanzu": "三途", "Nankai": "南海",
}

# --- Rescale to national canon ---
RAW25 = sum(c[3] for c in CANON)
RAW20 = sum(c[4] for c in CANON)
TARGET25, TARGET20 = 89608133, 90757004
F25, F20 = TARGET25 / RAW25, TARGET20 / RAW20

scaled = []
for iso, name, region, p25, p20, area in CANON:
    scaled.append([iso, name, region, round(p25 * F25), round(p20 * F20), area])
# fix rounding drift on the largest prefecture (Okami Metropolis)
d25 = TARGET25 - sum(r[3] for r in scaled)
d20 = TARGET20 - sum(r[4] for r in scaled)
scaled[0][3] += d25
scaled[0][4] += d20
print(f"scale factors: 2025 x{F25:.6f}  2020 x{F20:.6f}  (drift fix on Okami: {d25:+d} / {d20:+d})")

with open(OUT + r"\rescaled_prefectures.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["iso", "name", "region", "pop2025", "pop2020", "change_pct", "area_km2", "density"])
    for iso, name, region, p25, p20, area in scaled:
        w.writerow([iso, name, region, p25, p20, f"{(p25-p20)/p20*100:+.2f}", f"{area:.2f}", f"{p25/area:.1f}"])

# --- Aggregates ---
regions = {r: {"prefs": [], "pop25": 0, "pop20": 0, "area": 0.0} for r in REGION_ORDER}
for iso, name, region, p25, p20, area in scaled:
    regions[region]["prefs"].append(name)
    regions[region]["pop25"] += p25
    regions[region]["pop20"] += p20
    regions[region]["area"] += area

tot25 = sum(r["pop25"] for r in regions.values())
tot20 = sum(r["pop20"] for r in regions.values())
totarea = sum(r["area"] for r in regions.values())
print(f"NATIONAL CHECK: pop2025={tot25:,} (canon 89,608,133)  pop2020={tot20:,} (canon 90,757,004)  area={totarea:,.2f} (canon 200,221.94)")

for r in REGION_ORDER:
    d = regions[r]
    chg = (d["pop25"] - d["pop20"]) / d["pop20"] * 100
    print(f"{r:15s} prefs={len(d['prefs']):2d}  pop25={d['pop25']:>11,}  pop20={d['pop20']:>11,}  chg={chg:+.2f}%  area={d['area']:>10,.2f}  density={d['pop25']/d['area']:>8,.1f}")

with open(OUT + r"\region_aggregates.json", "w", encoding="utf-8") as f:
    json.dump({r: {**regions[r], "island": ISLAND[r], "color": COLORS[r], "kanji": KANJI[r]} for r in REGION_ORDER},
              f, ensure_ascii=False, indent=2)

# --- Map ---
name_to_region = {n: r for _, n, r, *_ in scaled}
g = gpd.read_file(MAP_DATA + r"\Okaiken Prefectures 20260608.shp")
g = g.set_crs(epsg=3857, allow_override=True)  # coords are Web-Mercator meters misdeclared as 4326

def norm(s):
    return s.replace(" Prefecture", "").replace(" Metropolis", "").strip()

g["match"] = g["Prefecture"].map(norm)
g["region"] = g["match"].map(lambda n: name_to_region.get(n) or name_to_region.get(n + " Metropolis"))
unmatched = g[g["region"].isna()]["Prefecture"].tolist()
if unmatched:
    print("UNMATCHED SHAPEFILE ROWS:", unmatched)
    raise SystemExit(1)

dissolved = g.dissolve(by="region").reset_index()

# Upload version: clean, no text, transparent bg
fig, ax = plt.subplots(figsize=(10, 12))
for _, row in dissolved.iterrows():
    gpd.GeoSeries([row.geometry], crs=g.crs).plot(
        ax=ax, color=COLORS[row["region"]], edgecolor="#4d4d4d", linewidth=0.6)
ax.set_axis_off()
fig.savefig(OUT + r"\Regions of Okaiken.svg", transparent=True, bbox_inches="tight", pad_inches=0)
fig.savefig(OUT + r"\Regions of Okaiken.png", transparent=True, bbox_inches="tight", pad_inches=0, dpi=300)
plt.close(fig)

# Debug version with labels
fig, ax = plt.subplots(figsize=(12, 14))
for _, row in dissolved.iterrows():
    gpd.GeoSeries([row.geometry], crs=g.crs).plot(
        ax=ax, color=COLORS[row["region"]], edgecolor="#4d4d4d", linewidth=0.6)
    c = row.geometry.representative_point()
    ax.annotate(row["region"], (c.x, c.y), ha="center", fontsize=11, weight="bold")
g.plot(ax=ax, facecolor="none", edgecolor="#808080", linewidth=0.25)
ax.set_axis_off()
fig.savefig(OUT + r"\Regions of Okaiken_DEBUG_labeled.png", bbox_inches="tight", dpi=150)
plt.close(fig)

print("Maps written:", OUT)
