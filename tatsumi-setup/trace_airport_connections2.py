import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

def find_nearby(pt, max_dist=0.5):
    results = []
    for _, row in or_s.iterrows():
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'OR', str(row.get('name_en', '')).strip(), str(row.get('line_name', '')).strip()))
    for _, row in metro.iterrows():
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'Metro', str(row.get('name_en', '')).strip(), str(row.get('line_code', '')).strip()))
    for _, row in priv.iterrows():
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'Private', str(row.get('name_en', '')).strip(), str(row.get('line_name', '')).strip()))
    results.sort()
    return results

# ============================================================
# Check OR Okami-Tobu Line: where does Hiryubashi connect?
# ============================================================
print("=== OR OKAMI-TOBU LINE CONNECTION ===\n")
tobu_line = or_s[or_s['line_name'] == 'OR Okami-Tobu Line'].sort_values('sequence')
hiryubashi = tobu_line.iloc[0]  # first station
print(f"Hiryubashi (OR Okami-Tobu Line start):")
nearby = find_nearby(hiryubashi.geometry, max_dist=0.5)
for d, sys_name, name, line in nearby:
    print(f"  {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")

# Check if Hiryubashi is also on OR Main Line or other OR lines
hiryubashi_or = or_s[or_s['name_en'] == 'Hiryubashi']
print(f"\nAll OR stations named 'Hiryubashi':")
for _, s in hiryubashi_or.iterrows():
    print(f"  line={s['line_name']}  pref={s.get('prefecture','')}")

# ============================================================
# Check Tokuden Airport Express: where does Funabashi connect?
# ============================================================
print("\n=== TOKUDEN AIRPORT EXPRESS — FUNABASHI CONNECTION ===\n")
tokuden = priv[priv['line_name'] == 'Tokuden Airport Express Line'].sort_values('sequence')
funabashi = tokuden.iloc[-1]  # last station
print(f"Funabashi (Tokuden Airport Express end):")
nearby = find_nearby(funabashi.geometry, max_dist=0.5)
for d, sys_name, name, line in nearby:
    print(f"  {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")

# Check all stations named Funabashi
funabashi_all = or_s[or_s['name_en'] == 'Funabashi']
print(f"\nAll OR stations named 'Funabashi':")
for _, s in funabashi_all.iterrows():
    print(f"  line={s['line_name']}  pref={s.get('prefecture','')}")

# Also check intermediate stations for OR connections
print(f"\nTokuden Airport Express — checking ALL stations for OR connections:")
for _, s in tokuden.iterrows():
    nearby = find_nearby(s.geometry, max_dist=0.3)
    or_nearby = [(d, n, l) for d, sy, n, l in nearby if sy == 'OR']
    if or_nearby:
        print(f"  {s['name_en']:<30s} → OR connections:")
        for d, n, l in or_nearby:
            print(f"    {d:.2f} km  {n:<30s} line={l}")

# ============================================================
# Check Fukuden Fukushima Airport Line: where does Yao connect?
# ============================================================
print("\n=== FUKUDEN FUKUSHIMA AIRPORT LINE — YAO CONNECTION ===\n")
fuku_priv = priv[priv['line_name'] == 'Fukuden Fukushima Airport Line'].sort_values('sequence')
for _, s in fuku_priv.iterrows():
    seq = s['sequence']
    seq_str = f"{int(seq):>3d}" if seq == seq else "  ?"
    nearby = find_nearby(s.geometry, max_dist=0.5)
    print(f"  {seq_str}. {s['name_en']:<30s} nearby:")
    for d, sys_name, name, line in nearby:
        print(f"    {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")

# Check all OR stations named Yao
yao_all = or_s[or_s['name_en'] == 'Yao']
print(f"\nAll OR stations named 'Yao':")
for _, s in yao_all.iterrows():
    print(f"  line={s['line_name']}  pref={s.get('prefecture','')}")

# ============================================================
# Check OR Tokuyama Hirao Airport Line — is it a dead stub?
# ============================================================
print("\n=== OR TOKUYAMA HIRAO AIRPORT LINE ===\n")
hirao_line = or_s[or_s['line_name'] == 'OR Tokuyama Hirao Airport Line']
print(f"Stations: {len(hirao_line)}")
for _, s in hirao_line.iterrows():
    nearby = find_nearby(s.geometry, max_dist=0.5)
    print(f"  {s['name_en']:<30s} nearby:")
    for d, sys_name, name, line in nearby:
        print(f"    {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")

# ============================================================
# Check OR Fukushima Airport Line — is it a dead stub?
# ============================================================
print("\n=== OR FUKUSHIMA AIRPORT LINE ===\n")
fuku_or_line = or_s[or_s['line_name'] == 'OR Fukushima Airport Line']
print(f"Stations: {len(fuku_or_line)}")
for _, s in fuku_or_line.iterrows():
    nearby = find_nearby(s.geometry, max_dist=0.5)
    print(f"  {s['name_en']:<30s} nearby:")
    for d, sys_name, name, line in nearby:
        print(f"    {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")
