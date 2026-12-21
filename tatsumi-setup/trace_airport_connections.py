import geopandas as gpd
import sys, math
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# ============================================================
# THREE AIRPORTS:
# 1. Okami Tobu Airport (OR + Metro I line)
# 2. Tokuyama Hirao Airport (OR + Private Tokuden Airport Express)
# 3. Fukushima Airport (OR + Private Fukuden Fukushima Airport)
# ============================================================

# Build a map of all stations by name for lookup
all_stations_map = defaultdict(list)  # name -> [(system, line, geometry)]
for _, row in or_s.iterrows():
    all_stations_map[str(row.get('name_en', '')).strip()].append(('OR', str(row.get('line_name', '')).strip(), row.geometry))
for _, row in metro.iterrows():
    all_stations_map[str(row.get('name_en', '')).strip()].append(('Metro', str(row.get('line_code', '')).strip(), row.geometry))
for _, row in priv.iterrows():
    all_stations_map[str(row.get('name_en', '')).strip()].append(('Private', str(row.get('line_name', '')).strip(), row.geometry))

# Find nearby stations (within 0.5 km) for a given point
def find_nearby(pt, system_filter=None, max_dist=0.5):
    results = []
    for _, row in or_s.iterrows():
        if system_filter and system_filter != 'OR': continue
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'OR', str(row.get('name_en', '')).strip(), str(row.get('line_name', '')).strip()))
    for _, row in metro.iterrows():
        if system_filter and system_filter != 'Metro': continue
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'Metro', str(row.get('name_en', '')).strip(), str(row.get('line_code', '')).strip()))
    for _, row in priv.iterrows():
        if system_filter and system_filter != 'Private': continue
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            results.append((d, 'Private', str(row.get('name_en', '')).strip(), str(row.get('line_name', '')).strip()))
    results.sort()
    return results

# ============================================================
# 1. OKAMI TOBU AIRPORT
# ============================================================
print("=" * 80)
print("1. OKAMI TOBU AIRPORT")
print("=" * 80)

# OR station
tobu_or = or_s[or_s['name_en'] == 'Okami-Tobu Airport']
print(f"\n  OR: Okami-Tobu Airport on OR Okami-Tobu Line")
print(f"  Line stations:")
tobu_line = or_s[or_s['line_name'] == 'OR Okami-Tobu Line'].sort_values('sequence')
for _, s in tobu_line.iterrows():
    seq = s['sequence']
    seq_str = f"  {int(seq):>3d}" if seq == seq else "   ?"
    print(f"    {seq_str}. {s['name_en']:<35s} pref={s.get('prefecture','')}")

# Metro stations
tobu_metro = metro[metro['name_en'].str.contains('Tobu Airport', case=False, na=False)]
print(f"\n  Metro: {len(tobu_metro)} stations on I (Imaichi) line")
for _, s in tobu_metro.iterrows():
    print(f"    {s['name_en']:<35s} line={s['line_code']}")

# Find the last station on the OR Okami-Tobu line (connection point)
last_tobu = tobu_line.iloc[-1]
last_name = str(last_tobu['name_en']).strip()
print(f"\n  OR Okami-Tobu Line terminus: {last_name}")
nearby = find_nearby(last_tobu.geometry, max_dist=0.5)
print(f"  Nearby stations (within 0.5 km):")
for d, sys_name, name, line in nearby:
    print(f"    {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")

# ============================================================
# 2. TOKUYAMA HIRAO AIRPORT
# ============================================================
print("\n" + "=" * 80)
print("2. TOKUYAMA HIRAO AIRPORT")
print("=" * 80)

# OR station
hirao_or = or_s[or_s['name_en'] == 'Tokuyama Hirao Airport']
print(f"\n  OR: Tokuyama Hirao Airport on OR Tokuyama Hirao Airport Line")
hirao_line = or_s[or_s['line_name'] == 'OR Tokuyama Hirao Airport Line'].sort_values('sequence')
for _, s in hirao_line.iterrows():
    seq = s['sequence']
    seq_str = f"  {int(seq):>3d}" if seq == seq else "   ?"
    print(f"    {seq_str}. {s['name_en']:<35s} pref={s.get('prefecture','')}")

# Private station
hirao_priv = priv[priv['name_en'] == 'Tokuyama Hirao Airport']
print(f"\n  Private: Tokuyama Hirao Airport on Tokuden Airport Express Line")
tokuden_line = priv[priv['line_name'] == 'Tokuden Airport Express Line'].sort_values('sequence')
print(f"  Tokuden Airport Express Line ({len(tokuden_line)} stations):")
for _, s in tokuden_line.iterrows():
    seq = s['sequence']
    seq_str = f"  {int(seq):>3d}" if seq == seq else "   ?"
    print(f"    {seq_str}. {s['name_en']:<35s}")

# Find connections at both ends of Tokuden Airport Express
first_tokuden = tokuden_line.iloc[0]
last_tokuden = tokuden_line.iloc[-1]
print(f"\n  Tokuden Airport Express endpoints:")
print(f"    Start: {first_tokuden['name_en']}")
nearby_start = find_nearby(first_tokuden.geometry, max_dist=0.5)
for d, sys_name, name, line in nearby_start:
    print(f"      {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")
print(f"    End: {last_tokuden['name_en']}")
nearby_end = find_nearby(last_tokuden.geometry, max_dist=0.5)
for d, sys_name, name, line in nearby_end:
    print(f"      {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")

# Where does OR Tokuyama Hirao Airport Line connect?
print(f"\n  OR Tokuyama Hirao Airport Line — where does it connect?")
hirao_pt = hirao_or.iloc[0].geometry
nearby_hirao = find_nearby(hirao_pt, max_dist=0.5)
for d, sys_name, name, line in nearby_hirao:
    print(f"    {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")

# ============================================================
# 3. FUKUSHIMA AIRPORT
# ============================================================
print("\n" + "=" * 80)
print("3. FUKUSHIMA AIRPORT")
print("=" * 80)

# OR station
fuku_or = or_s[or_s['name_en'] == 'Fukushima Airport']
print(f"\n  OR: Fukushima Airport on OR Fukushima Airport Line")
fuku_or_line = or_s[or_s['line_name'] == 'OR Fukushima Airport Line'].sort_values('sequence')
for _, s in fuku_or_line.iterrows():
    seq = s['sequence']
    seq_str = f"  {int(seq):>3d}" if seq == seq else "   ?"
    print(f"    {seq_str}. {s['name_en']:<35s} pref={s.get('prefecture','')}")

# Private station
fuku_priv = priv[priv['name_en'] == 'Fukushima Airport']
print(f"\n  Private: Fukushima Airport on Fukuden Fukushima Airport Line")
fuku_priv_line = priv[priv['line_name'] == 'Fukuden Fukushima Airport Line'].sort_values('sequence')
print(f"  Fukuden Fukushima Airport Line ({len(fuku_priv_line)} stations):")
for _, s in fuku_priv_line.iterrows():
    seq = s['sequence']
    seq_str = f"  {int(seq):>3d}" if seq == seq else "   ?"
    print(f"    {seq_str}. {s['name_en']:<35s}")

# Find connections
print(f"\n  OR Fukushima Airport Line — where does it connect?")
fuku_or_pt = fuku_or.iloc[0].geometry
nearby_fuku_or = find_nearby(fuku_or_pt, max_dist=0.5)
for d, sys_name, name, line in nearby_fuku_or:
    print(f"    {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")

# Private line connections
first_fuku_priv = fuku_priv_line.iloc[0]
last_fuku_priv = fuku_priv_line.iloc[-1]
print(f"\n  Fukuden Fukushima Airport Line endpoints:")
print(f"    Start: {first_fuku_priv['name_en']}")
nearby_fuku_start = find_nearby(first_fuku_priv.geometry, max_dist=0.5)
for d, sys_name, name, line in nearby_fuku_start:
    print(f"      {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")
print(f"    End: {last_fuku_priv['name_en']}")
nearby_fuku_end = find_nearby(last_fuku_priv.geometry, max_dist=0.5)
for d, sys_name, name, line in nearby_fuku_end:
    print(f"      {d:.2f} km  [{sys_name:>7s}] {name:<30s} line={line}")

# ============================================================
# 4. TRACE FULL CONNECTIONS BETWEEN AIRPORTS
# ============================================================
print("\n" + "=" * 80)
print("CONNECTION ANALYSIS")
print("=" * 80)

# For each airport, find which OR main lines it connects to
# Then trace if those OR lines connect to the other airports

# Get all OR line names
or_line_names = or_s['line_name'].unique()

# For each airport, find the OR lines that serve it (directly or via nearby station)
def find_connected_or_lines(pt, max_dist=0.5, depth=0):
    """Find OR lines connected to a point (directly or via nearby stations)."""
    if depth > 2:
        return set()
    
    lines = set()
    # Direct OR stations at this point
    for _, row in or_s.iterrows():
        if dist_km(pt, row.geometry) < 0.1:
            lines.add(str(row.get('line_name', '')).strip())
    
    # Nearby OR stations
    for _, row in or_s.iterrows():
        d = dist_km(pt, row.geometry)
        if 0 < d < max_dist:
            lines.add(str(row.get('line_name', '')).strip())
    
    return lines

print("\n  Okami Tobu Airport — connected OR lines:")
tobu_pt = tobu_or.iloc[0].geometry
tobu_lines = find_connected_or_lines(tobu_pt)
for l in sorted(tobu_lines):
    print(f"    {l}")

print("\n  Tokuyama Hirao Airport — connected OR lines:")
hirao_pt = hirao_or.iloc[0].geometry
hirao_lines = find_connected_or_lines(hirao_pt)
for l in sorted(hirao_lines):
    print(f"    {l}")

print("\n  Fukushima Airport — connected OR lines:")
fuku_pt = fuku_or.iloc[0].geometry
fuku_lines = find_connected_or_lines(fuku_pt)
for l in sorted(fuku_lines):
    print(f"    {l}")

# Check if OR Main Line connects all three
print("\n  OR Main Line stations at airports:")
main_line = or_s[or_s['line_name'] == 'OR Main Line'].sort_values('sequence')
for _, s in main_line.iterrows():
    name = str(s['name_en']).strip()
    if 'airport' in name.lower() or 'hirao' in name.lower():
        print(f"    {name}")
    # Check if near any airport
    for airport_name, airport_pt in [('Okami-Tobu Airport', tobu_pt), ('Tokuyama Hirao Airport', hirao_pt), ('Fukushima Airport', fuku_pt)]:
        if dist_km(s.geometry, airport_pt) < 0.5:
            print(f"    {name} — near {airport_name}")

# Check OR Okami-Tobu Line — where does it branch from?
print("\n  OR Okami-Tobu Line — all stations:")
for _, s in tobu_line.iterrows():
    seq = s['sequence']
    seq_str = f"  {int(seq):>3d}" if seq == seq else "   ?"
    nearby_stations = find_nearby(s.geometry, max_dist=0.3)
    nearby_str = ', '.join([f"{n}({sy})" for d, sy, n, l in nearby_stations[:3]])
    print(f"    {seq_str}. {s['name_en']:<30s} nearby: {nearby_str}")
