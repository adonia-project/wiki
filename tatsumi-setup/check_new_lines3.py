import geopandas as gpd, sys, math, re
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

def dk(p1, p2):
    dx = (p1.x - p2.x) * 106.5
    dy = (p1.y - p2.y) * 111.0
    return math.sqrt(dx*dx + dy*dy)

# === OYODO HUB CHECK ===
print("=== STATIONS NEAR OYODO (<2km) ===")
oyodo = priv[priv['name_en'] == 'Oyodo'].iloc[0]
oyodo_pt = oyodo.geometry

for label, gdf in [('Metro', metro), ('Private', priv), ('OR', or_s)]:
    for _, r in gdf.iterrows():
        d = dk(r.geometry, oyodo_pt)
        if d < 2.0 and d > 0.001:
            line = r.get('line_code', r.get('line_name', ''))
            print(f"  {label} {line}: {r['name_en']}  ({d:.3f}km)")

# Also check if any other Fukukyu lines pass through Oyodo
print("\n=== FUKUKYU LINES NEAR OYODO ===")
fuku_lines = priv[priv['line_name'].str.contains('Fukukyu', na=False)]
for ln in sorted(fuku_lines['line_name'].unique()):
    subset = fuku_lines[fuku_lines['line_name'] == ln].sort_values('sequence')
    print(f"\n  {ln} ({len(subset)} stations):")
    for _, r in subset.iterrows():
        d = dk(r.geometry, oyodo_pt)
        marker = " <-- OYODO" if r['name_en'] == 'Oyodo' else ""
        print(f"    seq={int(r['sequence']):>2}  {r['name_en']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  d_oyodo={d:.1f}km{marker}")

# === FUKUSHIMA LINE EXTENSION ===
print("\n\n=== FUKUSHIMA LINE - EXTENSION ANALYSIS ===")
fuku = or_s[or_s['line_name'] == 'OR Fukushima Line'].sort_values('sequence')
last = fuku.iloc[-1]
second_last = fuku.iloc[-2]
dx = (last.geometry.x - second_last.geometry.x)
dy = (last.geometry.y - second_last.y) if hasattr(second_last, 'y') else (last.geometry.y - second_last.geometry.y)
print(f"  Last: seq={int(last['sequence'])} {last['name_en']} ({last.geometry.y:.4f}, {last.geometry.x:.4f})")
print(f"  Prev: seq={int(second_last['sequence'])} {second_last['name_en']} ({second_last.geometry.y:.4f}, {second_last.geometry.x:.4f})")

# Direction from second-to-last to last
dx_dir = last.geometry.x - second_last.geometry.x
dy_dir = last.geometry.y - second_last.geometry.y
step_km = dk(last.geometry, second_last.geometry)
print(f"  Step: {step_km:.1f}km, direction: dx={dx_dir:.4f} dy={dy_dir:.4f}")

# Propose 5 new stations + Natori terminus at 30km from last
print("\n  Proposed extension (5 new stations + Natori, ~5km spacing):")
for i in range(1, 7):
    frac = i / 6.0
    new_lat = last.geometry.y + dy_dir * (step_km * i / step_km) * (5.0 / step_km) * (dy_dir / abs(dy_dir) if dy_dir != 0 else 0)
    # Simpler: just extend in same direction
    ratio = i * 5.0 / step_km  # 5km steps
    new_lon = last.geometry.x + dx_dir * ratio
    new_lat = last.geometry.y + dy_dir * ratio
    d_from_last = dk(last.geometry, type('P', (), {'x': new_lon, 'y': new_lat})())
    print(f"    +{i}: ({new_lat:.4f}, {new_lon:.4f})  d_from_last={d_from_last:.1f}km")

# === NISHI-HARUJIMA MAIN LINE - GEOGRAPHIC ORDER ===
print("\n\n=== NISHI-HARUJIMA MAIN LINE - SORTED BY LONGITUDE (west to east) ===")
nishi = or_s[or_s['line_name'] == 'OR Nishi-Harujima Main Line']
nishi_sorted = nishi.copy()
nishi_sorted['lon'] = nishi_sorted.geometry.x
nishi_sorted = nishi_sorted.sort_values('lon')

for _, r in nishi_sorted.iterrows():
    print(f"  ({r.geometry.y:.4f}, {r.geometry.x:.4f})  seq={int(r['sequence']):>2}  {r['name_en']:<25s}  {r.get('municipality','')}, {r.get('prefecture','')}")
