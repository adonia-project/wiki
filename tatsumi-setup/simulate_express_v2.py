import geopandas as gpd
import sys, math
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

or_lines = gpd.read_file(base + r'\OR Railways\Okami City Netwrok.gpkg')
metro_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
priv_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')

line_geoms = {}
for _, row in or_lines.iterrows():
    line_geoms[str(row.get('Line Name', '')).strip()] = row.geometry
for _, row in metro_lines.iterrows():
    line_geoms[str(row.get('Name', '')).strip()] = row.geometry
for _, row in priv_lines.iterrows():
    line_geoms[str(row.get('line_name', '')).strip()] = row.geometry

def line_length_km(geom):
    if geom.geom_type == 'LineString':
        total = 0
        coords = list(geom.coords)
        for i in range(1, len(coords)):
            dx = (coords[i][0] - coords[i-1][0]) * 106.5
            dy = (coords[i][1] - coords[i-1][1]) * 111.0
            total += math.sqrt(dx**2 + dy**2)
        return total
    elif geom.geom_type == 'MultiLineString':
        return sum(line_length_km(g) for g in geom.geoms)
    return 0

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# ============================================================
# OR ROUTE: Tobu Airport → Hirao Airport
# The OR Main Line goes from Okami Chuo south to Tokuyama (63 km from Chuo)
# The Hirao Airport Line branches off near Tokuyama
# Express stops only at: Airport, Chuo, major hubs, Tokuyama, Airport
# ============================================================

# OR route: only the relevant portion of OR Main Line (Chuo → Tokuyama = ~63 km)
# Not the full 478 km line!

or_main = or_s[or_s['line_name'] == 'OR Main Line'].sort_values('sequence')
# Only stations from Okami Chuo to Tokuyama (dist_chuo 0 to ~65)
or_main_segment = or_main[or_main['dist_from_chuo_km'] <= 65].copy()

# OR Iwashi Line: the airport branch connects to Iwashi, but for express
# we go Okami-Tobu → (short branch) → Iwashi Line → (junction) → OR Main → Tokuyama → Hirao
# Actually, the OR Okami-Tobu Line connects to OR Iwashi Line, and Iwashi connects to OR Main
# But for an EXPRESS, the train would go: Tobu Airport → Okami-Tobu Line → Iwashi (short section) → OR Main → south to Tokuyama → Hirao

# The Iwashi Line junction with OR Main is near Kamiyacho (dist_chuo 2.7 km)
# So the OR express goes: Tobu Airport → 4.8 km branch → Iwashi Line (2.7 km to Kamiyacho) → OR Main (Kamiyacho to Tokuyama ~60 km) → Hirao Airport Line (3.7 km)

# OR express stops — only major hubs
or_express_stops = [
    ('Okami-Tobu Airport', 'OR Okami-Tobu Line', 0),
    ('Hiryubashi', 'OR Okami-Tobu Line', 4.0),  # branch junction
    ('Kamiyacho', 'OR Iwashi Line', 6.7),  # Iwashi/Main junction
    ('Okami Chuo', 'OR Main Line', 9.3),  # central hub
    ('Minami Okami', 'OR Main Line', 16.7),  # hub + shinkansen
    ('Tobeguchi', 'OR Main Line', 18.2),  # hub
    ('Okami-Tobe', 'OR Main Line', 24.1),  # hub
    ('Kurose', 'OR Main Line', 37.3),  # hub
    ('Yonezawa', 'OR Main Line', 44.3),  # hub + shinkansen
    ('Tokuyama', 'OR Main Line', 71.7),  # hub + shinkansen
    ('Tokuyama Hirao Airport', 'OR Tokuyama Hirao Airport Line', 75.4),  # airport
]

# OR distances (using dist_from_chuo_km)
# Tobu Airport is at 9.1 km from Chuo
# Kamiyacho (Iwashi) is at 2.7 km from Chuo
# But the Tobu branch goes from ~9 km area to Iwashi, then south on Iwashi to Kamiyacho, then onto OR Main

# Let's calculate actual distances between stops
# OR Okami-Tobu Line: 4.8 km
# Iwashi from Tobu junction to Kamiyacho: ~2.0 km (estimate)
# OR Main from Kamiyacho (2.7 km from Chuo) to Tokuyama (63.1 km from Chuo) = 60.4 km
# OR Hirao Airport Line: 3.7 km
# Total OR: 4.8 + 2.0 + 60.4 + 3.7 = 70.9 km

or_segment_distances = [
    ('Okami-Tobu Airport → Hiryubashi', 4.8, 100),
    ('Hiryubashi → Kamiyacho (Iwashi)', 2.0, 120),
    ('Kamiyacho → Okami Chuo', 2.1, 130),
    ('Okami Chuo → Minami Okami', 7.5, 130),
    ('Minami Okami → Tobeguchi', 1.5, 130),
    ('Tobeguchi → Okami-Tobe', 5.9, 130),
    ('Okami-Tobe → Kurose', 13.2, 130),
    ('Kurose → Yonezawa', 7.0, 130),
    ('Yonezawa → Tokuyama', 27.4, 130),
    ('Tokuyama → Hirao Airport', 3.7, 100),
]

print("=" * 80)
print("OR AIRPORT EXPRESS: Tobu → Hirao")
print("=" * 80)
print(f"\n  Service: Tobu Airport Express (OR)")
print(f"  Operator: Okami Railways (OR)")
print(f"  Stop pattern: {len(or_segment_distances)} segments, {len(or_segment_distances)+1} stops")
print()

or_total_dist = 0
or_total_time = 0
print(f"  {'Segment':<45s} {'Dist':>6s} {'Speed':>6s} {'Time':>6s}")
print(f"  {'-'*70}")
for seg, dist, speed in or_segment_distances:
    time = dist / speed * 60
    or_total_dist += dist
    or_total_time += time
    print(f"  {seg:<45s} {dist:>5.1f}km {speed:>5d}km/h {time:>5.1f}m")

or_stops = len(or_segment_distances) + 1
or_dwell = or_stops * 1.5
or_total = or_total_time + or_dwell
print(f"  {'-'*70}")
print(f"  {'Travel time':<45s} {or_total_dist:>5.1f}km {'':>5s} {or_total_time:>5.1f}m")
print(f"  {'Dwell ('+str(or_stops)+' stops × 1.5 min)':<45s} {'':>5s} {'':>5s} {or_dwell:>5.1f}m")
print(f"  {'TOTAL':<45s} {or_total_dist:>5.1f}km {'':>5s} {or_total:>5.1f}m")
print(f"  Average speed: {or_total_dist / or_total_time * 60:.0f} km/h")

# ============================================================
# PRIVATE ROUTE: Tobu Airport → Hirao Airport
# Metro Imaichi (I) → Toukai-Imaichi Link → Toukai Main → Tokuden Airport Express
# Express stops at major stations only
# ============================================================

# Metro Imaichi: 17.8 km, 23 stations
# Express stops: Tobu Airport T1, Tobu Airport T2, Asahimachi Chuo, Kawabata Mon, Kachidoki, Asahi Nishi Park
# Actually, for an airport express, it would skip most metro stops
# Let's say: Airport T1, Airport T2, Asahimachi Chuo (city center), then through-service to Toukai

# Toukai Main Line: 66.4 km, 28 stations
# Express stops: Tamade (junction), a few major stops, Tachikawa (end)

# Tokuden Airport Express: 30.1 km, 12 stations
# This is already an airport express — stops at all 12 stations

priv_segment_distances = [
    ('Tobu Airport T1 → T2', 0.8, 80),
    ('T2 → Asahimachi Chuo', 8.5, 90),
    ('Asahimachi Chuo → Toukai-Imaichi Link', 2.0, 70),
    ('Toukai-Imaichi Link → Toukai Main (Tamade)', 1.5, 60),
    ('Tamade → Kuroseno', 15.0, 110),
    ('Kuroseno → Iwakunihara', 12.0, 110),
    ('Iwakunihara → Kakegawa', 8.0, 110),
    ('Kakegawa → Tachikawa', 15.0, 110),
    ('Tachikawa → Tokuden Airport Express', 2.0, 60),
    ('Tokuden Express: Funabashi → Oguchi', 3.0, 100),
    ('Oguchi → Matsuida', 3.0, 100),
    ('Matsuida → Toyokawa', 3.0, 100),
    ('Toyokawa → Nagara', 3.0, 100),
    ('Nagara → Tabuse', 3.0, 100),
    ('Tabuse → Kashiwa', 3.0, 100),
    ('Kashiwa → Hon-Iwakuni', 3.0, 100),
    ('Hon-Iwakuni → Iwakunishi', 3.0, 100),
    ('Iwakunishi → Gotsu', 3.0, 100),
    ('Gotsu → Hikarishi', 3.0, 100),
    ('Hikarishi → Hirao Airport', 1.1, 100),
]

print("\n" + "=" * 80)
print("PRIVATE AIRPORT EXPRESS: Tobu → Hirao")
print("=" * 80)
print(f"\n  Service: Tobu-Hirao Airport Express (Private through-service)")
print(f"  Operators: Okami Metro → Toukai Railway → Tokuden Railway")
print(f"  Stop pattern: {len(priv_segment_distances)} segments, {len(priv_segment_distances)+1} stops")
print()

priv_total_dist = 0
priv_total_time = 0
print(f"  {'Segment':<45s} {'Dist':>6s} {'Speed':>6s} {'Time':>6s}")
print(f"  {'-'*70}")
for seg, dist, speed in priv_segment_distances:
    time = dist / speed * 60
    priv_total_dist += dist
    priv_total_time += time
    print(f"  {seg:<45s} {dist:>5.1f}km {speed:>5d}km/h {time:>5.1f}m")

priv_stops = len(priv_segment_distances) + 1
priv_dwell = priv_stops * 1.0  # shorter dwell for private express
priv_total = priv_total_time + priv_dwell
print(f"  {'-'*70}")
print(f"  {'Travel time':<45s} {priv_total_dist:>5.1f}km {'':>5s} {priv_total_time:>5.1f}m")
print(f"  {'Dwell ('+str(priv_stops)+' stops × 1.0 min)':<45s} {'':>5s} {'':>5s} {priv_dwell:>5.1f}m")
print(f"  {'TOTAL':<45s} {priv_total_dist:>5.1f}km {'':>5s} {priv_total:>5.1f}m")
print(f"  Average speed: {priv_total_dist / priv_total_time * 60:.0f} km/h")

# ============================================================
# COMPARISON
# ============================================================
print("\n" + "=" * 80)
print("COMPARISON: OR vs PRIVATE AIRPORT EXPRESS")
print("=" * 80)

print(f"""
  ┌─────────────────────────────────────────────────────────────┐
  │                    OR Express    Private Express            │
  ├─────────────────────────────────────────────────────────────┤
  │ Operator         OR (single)     Metro→Toukai→Tokuden      │
  │ Route distance   {or_total_dist:>5.1f} km        {priv_total_dist:>5.1f} km              │
  │ Travel time      {or_total_time:>5.1f} min        {priv_total_time:>5.1f} min              │
  │ Dwell time       {or_dwell:>5.1f} min        {priv_dwell:>5.1f} min              │
  │ Total time       {or_total:>5.1f} min        {priv_total:>5.1f} min              │
  │ Stops            {or_stops:>5d}            {priv_stops:>5d}              │
  │ Avg speed        {or_total_dist/or_total_time*60:>5.0f} km/h        {priv_total_dist/priv_total_time*60:>5.0f} km/h              │
  └─────────────────────────────────────────────────────────────┘
""")

diff = abs(or_total - priv_total)
faster = "OR" if or_total < priv_total else "Private"
print(f"  {faster} Express is {diff:.1f} min faster")
print(f"  Route difference: {abs(or_total_dist - priv_total_dist):.1f} km")

# Frequency simulation
print("\n  --- SUGGESTED TIMETABLE (first service of the day) ---\n")
or_dep = 6 * 60  # 6:00 AM
priv_dep = 6 * 60 + 15  # 6:15 AM

print(f"  OR Express:    Dep {or_dep//60:02d}:{or_dep%60:02d}  →  Arr {int((or_dep+or_total)//60):02d}:{int((or_dep+or_total)%60):02d}  ({or_total:.0f} min)")
print(f"  Private Express: Dep {priv_dep//60:02d}:{priv_dep%60:02d}  →  Arr {int((priv_dep+priv_total)//60):02d}:{int((priv_dep+priv_total)%60):02d}  ({priv_total:.0f} min)")

# Every 30 min
print(f"\n  OR Express departures (every 30 min from 6:00):")
for i in range(5):
    dep = or_dep + i * 30
    arr = dep + int(or_total)
    print(f"    {dep//60:02d}:{dep%60:02d} → {arr//60:02d}:{arr%60:02d}")

print(f"\n  Private Express departures (every 30 min from 6:15):")
for i in range(5):
    dep = priv_dep + i * 30
    arr = dep + int(priv_total)
    print(f"    {dep//60:02d}:{dep%60:02d} → {arr//60:02d}:{arr%60:02d}")
