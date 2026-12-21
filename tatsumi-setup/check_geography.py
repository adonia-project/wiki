import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# ============================================================
# Check: Where is Akita actually located?
# Compare OR route vs Akitetsu route
# ============================================================

# Find Okami Chuo
chuo = or_s[or_s['name_en'] == 'Okami Chuo']
chuo_pt = chuo.iloc[0].geometry if len(chuo) > 0 else None
print(f"Okami Chuo: ({chuo_pt.x:.4f}, {chuo_pt.y:.4f})")

# Find Akita on OR Main Line
or_akita = or_s[(or_s['name_en'] == 'Akita') & (or_s['line_name'] == 'OR Main Line')]
if len(or_akita) > 0:
    or_akita_pt = or_akita.iloc[0].geometry
    print(f"OR Akita: ({or_akita_pt.x:.4f}, {or_akita_pt.y:.4f})  dist from Chuo = {dist_km(chuo_pt, or_akita_pt):.1f} km (straight line)")

# Find Yonezawa on OR Main Line
or_yonezawa = or_s[(or_s['name_en'] == 'Yonezawa') & (or_s['line_name'] == 'OR Main Line')]
if len(or_yonezawa) > 0:
    or_yz_pt = or_yonezawa.iloc[0].geometry
    print(f"OR Yonezawa: ({or_yz_pt.x:.4f}, {or_yz_pt.y:.4f})  dist from Chuo = {dist_km(chuo_pt, or_yz_pt):.1f} km (straight line)")

# Find Tokuyama on OR Main Line
or_tokuyama = or_s[(or_s['name_en'] == 'Tokuyama') & (or_s['line_name'] == 'OR Main Line')]
if len(or_tokuyama) > 0:
    or_tk_pt = or_tokuyama.iloc[0].geometry
    print(f"OR Tokuyama: ({or_tk_pt.x:.4f}, {or_tk_pt.y:.4f})  dist from Chuo = {dist_km(chuo_pt, or_tk_pt):.1f} km (straight line)")

# Find Akita on Akitetsu
akita_priv = priv[priv['name_en'] == 'Akita']
if len(akita_priv) > 0:
    for _, s in akita_priv.iterrows():
        print(f"Private Akita: ({s.geometry.x:.4f}, {s.geometry.y:.4f})  line={s.get('line_name','')}  dist from Chuo = {dist_km(chuo_pt, s.geometry):.1f} km (straight line)")

# ============================================================
# OR Main Line route: Chuo → Yonezawa → Tokuyama → Akita
# Show the actual path
# ============================================================
print("\n=== OR MAIN LINE ROUTE: Chuo → Akita ===\n")
or_main = or_s[or_s['line_name'] == 'OR Main Line'].sort_values('sequence')
or_segment = or_main[or_main['dist_from_chuo_km'] <= 82]

prev_pt = chuo_pt
cumulative_km = 0
print(f"  {'Station':<25s} {'Coords':>20s} {'Dist from prev':>14s} {'Cumulative':>12s} {'Dist from Chuo (line)':>20s}")
print(f"  {'-'*95}")
for _, s in or_segment.iterrows():
    name = str(s.get('name_en', '')).strip()
    d_prev = dist_km(prev_pt, s.geometry)
    cumulative_km += d_prev
    d_chuo = dist_km(chuo_pt, s.geometry)
    print(f"  {name:<25s} ({s.geometry.x:.4f}, {s.geometry.y:.4f}) {d_prev:>12.1f} km {cumulative_km:>10.1f} km {d_chuo:>18.1f} km (straight)")
    prev_pt = s.geometry

# ============================================================
# Akitetsu Akita Line route
# ============================================================
print("\n=== AKITETSU AKITA LINE ROUTE ===\n")
akita_line = priv[priv['line_name'] == 'Akitetsu Akita Line'].sort_values('sequence')

# Find the start point (closest to Okami city)
if len(akita_line) > 0:
    start_pt = akita_line.iloc[0].geometry
    print(f"  Start: {akita_line.iloc[0]['name_en']} ({start_pt.x:.4f}, {start_pt.y:.4f})")
    print(f"  Dist from Chuo: {dist_km(chuo_pt, start_pt):.1f} km (straight line)")

prev_pt = akita_line.iloc[0].geometry if len(akita_line) > 0 else None
cumulative_km = 0
print(f"\n  {'Station':<25s} {'Coords':>20s} {'Dist from prev':>14s} {'Cumulative':>12s} {'Dist from Chuo (straight)':>25s}")
print(f"  {'-'*100}")
for _, s in akita_line.iterrows():
    name = str(s.get('name_en', '')).strip()
    d_prev = dist_km(prev_pt, s.geometry) if prev_pt else 0
    cumulative_km += d_prev
    d_chuo = dist_km(chuo_pt, s.geometry)
    print(f"  {name:<25s} ({s.geometry.x:.4f}, {s.geometry.y:.4f}) {d_prev:>12.1f} km {cumulative_km:>10.1f} km {d_chuo:>23.1f} km")
    prev_pt = s.geometry

# ============================================================
# Compare: OR route distance vs Akitetsu route distance
# OR goes Chuo → Yonezawa → Tokuyama → Akita (roundabout)
# Akitetsu goes directly (tunnel through mountain)
# ============================================================
print("\n=== ROUTE COMPARISON ===\n")

# OR: sum of segment distances along the Main Line
or_main = or_s[or_s['line_name'] == 'OR Main Line'].sort_values('sequence')
or_segment = or_main[or_main['dist_from_chuo_km'] <= 82]
or_route_km = 0
prev = chuo_pt
for _, s in or_segment.iterrows():
    or_route_km += dist_km(prev, s.geometry)
    prev = s.geometry
print(f"  OR Main Line: Chuo → Akita = {or_route_km:.1f} km (sum of segments)")
print(f"    Goes through: Yonezawa ({dist_km(chuo_pt, or_yz_pt):.0f}km straight) → Tokuyama ({dist_km(chuo_pt, or_tk_pt):.0f}km straight) → Akita ({dist_km(chuo_pt, or_akita_pt):.0f}km straight)")

# Akitetsu: sum of segment distances
akita_line = priv[priv['line_name'] == 'Akitetsu Akita Line'].sort_values('sequence')
priv_route_km = 0
prev = akita_line.iloc[0].geometry
for _, s in akita_line.iterrows():
    priv_route_km += dist_km(prev, s.geometry)
    prev = s.geometry
print(f"  Akitetsu: start → end = {priv_route_km:.1f} km (sum of segments)")

# Straight line distance
straight = dist_km(chuo_pt, or_akita_pt)
print(f"  Straight line Chuo → Akita = {straight:.1f} km")
print(f"  OR route / straight = {or_route_km/straight:.1f}x (indirectness)")
print(f"  Akitetsu route / straight = {priv_route_km/straight:.1f}x (indirectness)")

# ============================================================
# Check all 6 corridors: straight line vs actual route
# ============================================================
print("\n=== ALL CORRIDORS: STRAIGHT LINE vs ROUTE ===\n")

destinations = ['Akita', 'Yonezawa', 'Tokuyama', 'Fukushima', 'Okazaki', 'Hon-Yamagata']
for dest in destinations:
    # Find on OR
    or_match = or_s[or_s['name_en'] == dest]
    if len(or_match) == 0:
        or_match = or_s[or_s['name_en'].str.contains(dest, na=False)]
    if len(or_match) > 0:
        dest_pt = or_match.iloc[0].geometry
        straight = dist_km(chuo_pt, dest_pt)
        print(f"  {dest:<20s} straight from Chuo = {straight:>5.1f} km  coords=({dest_pt.x:.4f}, {dest_pt.y:.4f})")
