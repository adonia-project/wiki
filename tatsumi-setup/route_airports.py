import geopandas as gpd
from shapely.geometry import Point
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Find Hirao Airport and Tobu Airport
hirao = None
tobu = None
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Hirao Airport' in name or 'Hirao' in name:
        hirao = row
    if 'Tobu Airport' in name:
        tobu = row

print("=== AIRPORT STATIONS ===\n")
print(f"  Hirao Airport: {str(hirao.get('name_en','').strip())}  ({hirao.geometry.x:.4f}, {hirao.geometry.y:.4f})")
print(f"    Line: {str(hirao.get('line_name','').strip())}  s{int(hirao.get('sequence',0)):02d}")
print(f"    Mun: {str(hirao.get('municipality','').strip())}  Pref: {str(hirao.get('prefecture','').strip())}")
print(f"\n  Tobu Airport: {str(tobu.get('name_en','').strip())}  ({tobu.geometry.x:.4f}, {tobu.geometry.y:.4f})")
print(f"    Line: {str(tobu.get('line_name','').strip())}  s{int(tobu.get('sequence',0)):02d}")
print(f"    Mun: {str(tobu.get('municipality','').strip())}  Pref: {str(tobu.get('prefecture','').strip())}")

# Find the line for Hirao Airport
hirao_line = str(hirao.get('line_name', '')).strip()
print(f"\n  Hirao is on: {hirao_line}")

# Hirao Airport is on "OR Tokuyama Hirao Airport Line" — a 1-station branch
# It connects to the Main Line at Tokuyama (s49)
# Tobu Airport is on "OR Okami-Tobu Line" — a 3-station line
# It connects to the Iwashi Line at Hiryu-bashi (s01)

# Let's trace the route:
# Hirao Airport -> (Airport Line) -> Tokuyama (Main Line s49) -> Main Line -> Okami Chuo (Main Line s01)
# -> Loop Line or Iwashi Line -> Tobu Airport

# Actually, let's figure out the best route:
# From Tokuyama (Main Line s49), go north on Main Line to Okami Chuo (Main Line s01)
# Then transfer to Iwashi Line -> Okami-Tobu Line -> Tobu Airport

# OR: From Tokuyama, go north on Main Line, transfer to Iwashi Line at some point

# Let's trace the full route step by step

# First, let's see what the Tobu Airport line connects to
print(f"\n=== OKAMI-TOBU LINE STATIONS ===\n")
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    if 'Tobu' in line:
        name = str(row.get('name_en', '')).strip()
        seq = int(row.get('sequence', 0))
        d = row.get('dist_from_chuo_km', 0)
        hub = row.get('is_hub', False)
        or_ic = str(row.get('or_interchange', '')).strip()
        hub_info = str(row.get('hub_info', '')).strip()
        print(f"  s{seq:02d}  {name:30s}  d={d:.1f}km  hub={hub}  or_ic={or_ic}  hub_info={hub_info}")

# Get Main Line stations in order
print(f"\n=== MAIN LINE STATIONS (Tokuyama to Okami Chuo) ===\n")
main_line_stations = []
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    if line == 'OR Main Line':
        seq = int(row.get('sequence', 0))
        name = str(row.get('name_en', '')).strip()
        d = float(row.get('dist_from_chuo_km', 0))
        hub = bool(row.get('is_hub', False))
        or_ic = str(row.get('or_interchange', '')).strip()
        main_line_stations.append((seq, name, d, hub, or_ic))

# Sort by sequence
main_line_stations.sort()

# Print from Tokuyama (s49) north to Okami Chuo (s01)
for seq, name, d, hub, or_ic in main_line_stations:
    if 1 <= seq <= 49:
        marker = ""
        if or_ic and or_ic != 'None' and or_ic != 'nan':
            marker = f"  [IC: {or_ic}]"
        if hub:
            marker += " [HUB]"
        print(f"  s{seq:02d}  {name:30s}  d={d:.1f}km{marker}")

# Get Iwashi Line stations
print(f"\n=== IWASHI LINE STATIONS (Kamiya-cho to Tobu connection) ===\n")
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    if line == 'OR Iwashi Line':
        seq = int(row.get('sequence', 0))
        name = str(row.get('name_en', '')).strip()
        d = float(row.get('dist_from_chuo_km', 0))
        hub = bool(row.get('is_hub', False))
        or_ic = str(row.get('or_interchange', '')).strip()
        hub_info = str(row.get('hub_info', '')).strip()
        marker = ""
        if or_ic and or_ic != 'None' and or_ic != 'nan':
            marker = f"  [IC: {or_ic}]"
        if hub:
            marker += " [HUB]"
        print(f"  s{seq:02d}  {name:30s}  d={d:.1f}km{marker}")

# Now calculate the route:
# Hirao Airport -> Tokuyama (Main Line s49) -> Main Line north -> Okami Chuo (s01)
# -> transfer to Loop Line at Okami Chuo -> Kamiya-cho (Loop s05 / Iwashi s01)
# -> Iwashi Line -> Hiryu-bashi (Iwashi s06 area?) -> Tobu Line -> Tobu Airport

# Actually, let's find the connection point
# Tobu Line s01 Hiryu-bashi has hub_info=HUB: OR Iwashi Line
# So the Tobu Line connects to the Iwashi Line at Hiryu-bashi

# Where is Hiryu-bashi on the Iwashi Line?
print(f"\n=== CONNECTION POINTS ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Hiryu-bashi':
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        d = float(row.get('dist_from_chuo_km', 0))
        pt = row.geometry
        print(f"  Hiryu-bashi: {line} s{seq:02d}  d={d:.1f}km  ({pt.x:.4f}, {pt.y:.4f})")

# Calculate distances between consecutive stations on the route
def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Route: Hirao Airport -> Tokuyama -> Main Line north -> Okami Chuo -> Loop -> Kamiya-cho -> Iwashi -> Hiryu-bashi -> Tobu Airport
# Let's trace this

route = []

# 1. Hirao Airport to Tokuyama (Airport Line)
hirao_pt = hirao.geometry
tokuyama_pt = None
for _, row in stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Tokuyama' and str(row.get('line_name', '')).strip() == 'OR Main Line':
        tokuyama_pt = row.geometry
        break

d_hirao_tokuyama = dist_km(hirao_pt, tokuyama_pt)
print(f"\n  Hirao Airport -> Tokuyama: {d_hirao_tokuyama:.1f}km")

# 2. Main Line: Tokuyama (s49) to Okami Chuo (s01)
# Get all Main Line stations from s01 to s49, sorted by sequence
ml_stations = []
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    if line == 'OR Main Line':
        seq = int(row.get('sequence', 0))
        if 1 <= seq <= 49:
            ml_stations.append((seq, row.geometry, str(row.get('name_en', '')).strip()))

ml_stations.sort()
main_line_dist = 0
for i in range(len(ml_stations)-1):
    d = dist_km(ml_stations[i][1], ml_stations[i+1][1])
    main_line_dist += d

print(f"  Tokuyama (s49) -> Okami Chuo (s01) via Main Line: {main_line_dist:.1f}km ({len(ml_stations)} stations)")

# 3. Okami Chuo to Kamiya-cho (Loop Line s01 -> s05)
loop_stations = []
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    if line == 'OR Okami Loop Line':
        seq = int(row.get('sequence', 0))
        if 1 <= seq <= 5:
            loop_stations.append((seq, row.geometry, str(row.get('name_en', '')).strip()))

loop_stations.sort()
loop_dist = 0
for i in range(len(loop_stations)-1):
    d = dist_km(loop_stations[i][1], loop_stations[i+1][1])
    loop_dist += d

print(f"  Okami Chuo (s01) -> Kamiya-cho (s05) via Loop: {loop_dist:.1f}km ({len(loop_stations)} stations)")

# 4. Kamiya-cho to Hiryu-bashi (Iwashi Line)
# Find Kamiya-cho on Iwashi Line and Hiryu-bashi
iwashi_stations = []
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    if line == 'OR Iwashi Line':
        seq = int(row.get('sequence', 0))
        name = str(row.get('name_en', '')).strip()
        iwashi_stations.append((seq, row.geometry, name))

iwashi_stations.sort()
# Find Kamiya-cho (s01) and Hiryu-bashi connection
# Hiryu-bashi is on the Tobu Line, not Iwashi Line. Let me find where it connects.
# The Tobu Line s01 Hiryu-bashi has hub_info=HUB: OR Iwashi Line
# So it connects to the Iwashi Line at some station. Let me find which Iwashi station is closest.

hiryu_pt = None
for _, row in stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Hiryu-bashi':
        hiryu_pt = row.geometry
        break

# Find closest Iwashi Line station to Hiryu-bashi
best_d = 999
best_iwashi = None
for seq, pt, name in iwashi_stations:
    d = dist_km(pt, hiryu_pt)
    if d < best_d:
        best_d = d
        best_iwashi = (seq, name, pt)

print(f"  Hiryu-bashi connects to Iwashi Line at: {best_iwashi[1]} (s{best_iwashi[0]:02d}), distance={best_d:.1f}km")

# Distance from Kamiya-cho (Iwashi s01) to the connection point
iwashi_to_hiryu = 0
found_start = False
for i in range(len(iwashi_stations)-1):
    if iwashi_stations[i][0] == 1:  # Kamiya-cho
        found_start = True
    if found_start:
        d = dist_km(iwashi_stations[i][1], iwashi_stations[i+1][1])
        iwashi_to_hiryu += d
    if iwashi_stations[i+1][0] == best_iwashi[0]:
        break

print(f"  Kamiya-cho (s01) -> {best_iwashi[1]} (s{best_iwashi[0]:02d}) via Iwashi: {iwashi_to_hiryu:.1f}km")

# 5. Hiryu-bashi to Tobu Airport (Tobu Line)
tobu_stations = []
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    if line == 'OR Okami-Tobu Line':
        seq = int(row.get('sequence', 0))
        tobu_stations.append((seq, row.geometry, str(row.get('name_en', '')).strip()))

tobu_stations.sort()
tobu_dist = 0
for i in range(len(tobu_stations)-1):
    d = dist_km(tobu_stations[i][1], tobu_stations[i+1][1])
    tobu_dist += d

print(f"  Hiryu-bashi (s01) -> Tobu Airport (s03) via Tobu Line: {tobu_dist:.1f}km ({len(tobu_stations)} stations)")

# Total distance
total = d_hirao_tokuyama + main_line_dist + loop_dist + iwashi_to_hiryu + tobu_dist
print(f"\n=== TOTAL ROUTE DISTANCE ===")
print(f"  {total:.1f}km")

# Estimate travel times
# Regular OR (local): stops at every station, ~60km/h average
# Rapid: skips smaller stations, ~75km/h average  
# Limited Express: stops only at major stations, ~90km/h average

# Count total stations on route
total_stations = 1 + len(ml_stations) + len(loop_stations) - 1 + 3  # approx
print(f"\n=== ESTIMATED TRAVEL TIMES ===\n")
print(f"  Total distance: ~{total:.0f}km")
print(f"  Total stops (local): ~{total_stations}")

# Regular: 60km/h + 2 min per stop
local_time = total / 60 * 60 + total_stations * 2  # minutes
print(f"\n  Local (all stops, ~60km/h, 2min/stop):")
print(f"    Time: {local_time:.0f} minutes ({local_time/60:.1f} hours)")

# Rapid: 75km/h, skip ~60% of stations, 1.5 min per stop
rapid_stops = int(total_stations * 0.4)
rapid_time = total / 75 * 60 + rapid_stops * 1.5
print(f"\n  Rapid (~75km/h, {rapid_stops} stops, 1.5min/stop):")
print(f"    Time: {rapid_time:.0f} minutes ({rapid_time/60:.1f} hours)")

# Limited Express: 90km/h, stop only at major stations (~15% of stops), 2 min per stop
le_stops = int(total_stations * 0.15)
le_time = total / 90 * 60 + le_stops * 2
print(f"\n  Limited Express (~90km/h, {le_stops} stops, 2min/stop):")
print(f"    Time: {le_time:.0f} minutes ({le_time/60:.1f} hours)")

# Also consider: the route requires transfers
# Transfer 1: Main Line -> Loop Line at Okami Chuo
# Transfer 2: Loop Line -> Iwashi Line at Kamiya-cho
# Transfer 3: Iwashi Line -> Tobu Line at Hiryu-bashi
print(f"\n  Transfers required: 3 (Okami Chuo, Kamiya-cho, Hiryu-bashi)")
print(f"  Add 5 min per transfer = 15 min")
print(f"\n  Local with transfers: {local_time + 15:.0f} min ({(local_time + 15)/60:.1f} hrs)")
print(f"  Rapid with transfers: {rapid_time + 15:.0f} min ({(rapid_time + 15)/60:.1f} hrs)")
print(f"  Limited Express with transfers: {le_time + 15:.0f} min ({(le_time + 15)/60:.1f} hrs)")

# For the direct express (no transfers, new train):
print(f"\n=== NEW DIRECT AIRPORT EXPRESS (no transfers) ===")
print(f"  Distance: ~{total:.0f}km")
print(f"  At 90km/h with {le_stops} stops: {le_time:.0f} min ({le_time/60:.1f} hrs)")
print(f"  At 100km/h with {le_stops} stops: {total/100*60 + le_stops*2:.0f} min ({(total/100*60 + le_stops*2)/60:.1f} hrs)")
print(f"  At 110km/h with {le_stops} stops: {total/110*60 + le_stops*2:.0f} min ({(total/110*60 + le_stops*2)/60:.1f} hrs)")
