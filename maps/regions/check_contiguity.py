import geopandas as gpd
from shapely.ops import unary_union

MAP_DATA = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data"
g = gpd.read_file(MAP_DATA + r"\Okaiken Prefectures 20260608.shp")
g = g.set_crs(epsg=3857, allow_override=True)
g["name"] = g["Prefecture"].str.replace(" Prefecture", "", regex=False).str.strip()

# buffer slightly to catch coastline-touching (shared borders digitized imperfectly)
geoms = {r["name"]: r.geometry.buffer(500) for _, r in g.iterrows()}
names = list(geoms)
adj = {n: set() for n in names}
for i, a in enumerate(names):
    for b in names[i+1:]:
        if geoms[a].intersects(geoms[b]):
            adj[a].add(b); adj[b].add(a)

REGIONS = {
    "Tokami": ["Okami Metropolis", "Miyagi", "Fukushima"],
    "Okami": ["Okazaki", "Yamagata", "Yonezawa", "Tokuyama", "Hirogawa", "Kofu"],
    "Urakawa": ["Iwate", "Akita", "Ishiwara"],
    "Ishijima": ["Aizawa","Ogasawara","Gunma","Shiga","Tochigi","Ishijima","Ehime","Noto","Haruno","Shimabara","Kiso","Tachibara","Suzuka"],
    "Miseto": ["Toyozawa Metropolis","Mito","Ise","Mie","Seto"],
    "Soma": ["Saitama","Kochi"],
    "Nakayagikoshu": ["Kurosaki","Nagayama","Obama","Kagami"],
    "Sanzu": ["Okayama","Tosa","Naruto","Shiogami"],
    "Nankai": ["Nagato","Sakai","Mizuno","Uruwa","Mutsu","Aomori","Oita","Kii"],
}

def components(members):
    seen, comps = set(), []
    for m in members:
        if m in seen: continue
        stack, comp = [m], set()
        while stack:
            n = stack.pop()
            if n in comp: continue
            comp.add(n)
            stack.extend(adj[n] & set(members) - comp)
        comps.append(comp); seen |= comp
    return comps

for region, members in REGIONS.items():
    comps = components(members)
    status = "OK contiguous" if len(comps) == 1 else f"NON-CONTIGUOUS: {comps}"
    print(f"{region:15s} {status}")

print("\n--- Harujima adjacency detail ---")
for n in ["Iwate","Akita","Ishiwara","Miyagi","Fukushima","Okami Metropolis","Yamagata","Yonezawa","Okazaki","Tokuyama","Hirogawa","Kofu"]:
    print(f"{n:18s} -> {sorted(adj[n])}")
