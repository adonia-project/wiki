import geopandas as gpd, sys, math, re
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')

def dk(p1, p2):
    dx = (p1.x - p2.x) * 106.5
    dy = (p1.y - p2.y) * 111.0
    return math.sqrt(dx*dx + dy*dy)

# 1. Check what's near Oyodo
oyodo_pt = Point(157.8556, -17.3478)
print("=== STATIONS NEAR OYODO (<2km) ===")
for label, gdf in [('Metro', metro), ('Private', priv), ('OR', or_s)]:
    for _, r in gdf.iterrows():
        d = dk(r.geometry, oyodo_pt)
        if d < 2.0:
            line = r.get('line_code', r.get('line_name', ''))
            print(f"  {label} {line}: {r['name_en']}  ({d:.3f}km)")

# 2. Show the Fukushima Line direction and current terminus
print("\n=== FUKUSHIMA LINE - LAST 5 STATIONS ===")
fuku = or_s[or_s['line_name'] == 'OR Fukushima Line'].sort_values('sequence')
for _, r in fuku.tail(5).iterrows():
    print(f"  seq={int(r['sequence'])}  {r['name_en']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  pref={r.get('prefecture','')}  muni={r.get('municipality','')}")

# Direction from seq 22 to seq 23
f22 = fuku[fuku['sequence'] == 22].iloc[0]
f23 = fuku[fuku['sequence'] == 23].iloc[0]
dx = (f23.geometry.x - f22.geometry.x)
dy = (f23.geometry.y - f22.geometry.y)
print(f"\n  Direction: dx={dx:.4f} deg lon, dy={dy:.4f} deg lat")
print(f"  Distance: {dk(f22.geometry, f23.geometry):.1f}km")
print(f"  Bearing: {'S' if dy < 0 else 'N'}{'W' if dx < 0 else 'E'}")

# 3. Nishi-Harujima Main Line - geographic sort
print("\n=== NISHI-HARUJIMA MAIN LINE - SORTED BY LONGITUDE (west to east) ===")
nishi = or_s[or_s['line_name'] == 'OR Nishi-Harujima Main Line'].copy()
nishi_sorted = nishi.sort_values('geometry.x')
for i, (_, r) in enumerate(nishi_sorted.iterrows(), 1):
    print(f"  geo_seq={i:>2}  orig_seq={int(r['sequence']):>2}  {r['name_en']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  pref={r.get('prefecture','')}  muni={r.get('municipality','')}")

# 4. Check which Nishi-Harujima stations are near Fukushima Line stations
print("\n=== NISHI-HARUJIMA STATIONS NEAR FUKUSHIMA LINE (<1km) ===")
for _, r1 in nishi.iterrows():
    for _, r2 in fuku.iterrows():
        d = dk(r1.geometry, r2.geometry)
        if d < 1.0:
            print(f"  {r1['name_en']:<25s} <-> {r2['name_en']:<25s}  d={d:.3f}km")

# 5. Check Private lines near Oyodo for hub
print("\n=== FUKUKYU TOMIOKA LINE ===")
tomioka = priv[priv['line_name'] == 'Fukukyu Tomioka Line'].sort_values('sequence')
for _, r in tomioka.iterrows():
    d_oyodo = dk(r.geometry, oyodo_pt)
    marker = " *** OYODO" if 'Oyodo' in str(r.get('name_en', '')) else ""
    print(f"  seq={r.get('sequence','?'):>3}  {r['name_en']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  d_oyodo={d_oyodo:.2f}km{marker}")

print("\n=== FUKUKYU FUKUSHIMA LINE (last 10) ===")
fukush = priv[priv['line_name'] == 'Fukukyu Fukushima Line'].sort_values('sequence')
for _, r in fukush.tail(10).iterrows():
    d_oyodo = dk(r.geometry, oyodo_pt)
    print(f"  seq={r.get('sequence','?'):>3}  {r['name_en']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  d_oyodo={d_oyodo:.2f}km")
