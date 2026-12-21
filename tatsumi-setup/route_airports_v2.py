import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Use the dist_from_chuo_km field for actual distances
# Route: Hirao Airport -> Tokuyama -> Main Line -> Okami Chuo -> Loop -> Kamiya-cho -> Iwashi -> Hiryu-bashi -> Tobu Airport

def get_station(line_name, seq):
    for _, row in stations.iterrows():
        if str(row.get('line_name', '')).strip() == line_name and int(row.get('sequence', 0)) == seq:
            return row
    return None

def dist_km_pt(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# 1. Hirao Airport to Tokuyama
hirao = get_station('OR Tokuyama Hirao Airport Line', 1)
tokuyama = get_station('OR Main Line', 49)
d1 = dist_km_pt(hirao.geometry, tokuyama.geometry)

# 2. Main Line: Tokuyama (s49, d=63.1km) to Okami Chuo (s01, d=0.6km)
# Use the dist_from_chuo_km field — difference is the line distance
main_line_dist = abs(float(tokuyama.get('dist_from_chuo_km')) - float(get_station('OR Main Line', 1).get('dist_from_chuo_km')))

# Count Main Line stations from s01 to s49
ml_count = 0
for _, row in stations.iterrows():
    if str(row.get('line_name', '')).strip() == 'OR Main Line':
        seq = int(row.get('sequence', 0))
        if 1 <= seq <= 49:
            ml_count += 1

# 3. Okami Chuo to Kamiya-cho (Loop Line)
# Loop s01 (d=0.0) to s05 (d=3.4km) — use dist_from_chuo
loop_dist = abs(float(get_station('OR Okami Loop Line', 5).get('dist_from_chuo_km')) - float(get_station('OR Okami Loop Line', 1).get('dist_from_chuo_km')))
loop_count = 5  # s01 to s05

# 4. Kamiya-cho to Eikou-cho (Iwashi Line) — Eikou-cho is the closest to Hiryu-bashi
# Actually, let me find the Iwashi station closest to Hiryu-bashi
hiryu = get_station('OR Okami-Tobu Line', 1)
best_d = 999
best_iwashi_seq = None
best_iwashi_name = None
for _, row in stations.iterrows():
    if str(row.get('line_name', '')).strip() == 'OR Iwashi Line':
        d = dist_km_pt(row.geometry, hiryu.geometry)
        if d < best_d:
            best_d = d
            best_iwashi_seq = int(row.get('sequence', 0))
            best_iwashi_name = str(row.get('name_en', '')).strip()

# Distance from Iwashi s01 (Kamiya-cho) to the connection station
iwashi_start = get_station('OR Iwashi Line', 1)
iwashi_end = get_station('OR Iwashi Line', best_iwashi_seq)
iwashi_dist = abs(float(iwashi_end.get('dist_from_chuo_km')) - float(iwashi_start.get('dist_from_chuo_km')))

# Count Iwashi stations
iwashi_count = 0
for _, row in stations.iterrows():
    if str(row.get('line_name', '')).strip() == 'OR Iwashi Line':
        seq = int(row.get('sequence', 0))
        if 1 <= seq <= best_iwashi_seq:
            iwashi_count += 1

# 5. Hiryu-bashi to Tobu Airport (Tobu Line)
tobu_start = get_station('OR Okami-Tobu Line', 1)
tobu_end = get_station('OR Okami-Tobu Line', 3)
tobu_dist = abs(float(tobu_end.get('dist_from_chuo_km')) - float(tobu_start.get('dist_from_chuo_km')))
tobu_count = 3

# Total
total_dist = d1 + main_line_dist + loop_dist + iwashi_dist + tobu_dist
total_stations = 1 + ml_count + loop_count + iwashi_count + tobu_count

print("=== ROUTE: HIRAO AIRPORT -> TOBU AIRPORT ===\n")
print(f"  1. Hirao Airport -> Tokuyama (Airport Line):     {d1:.1f} km  (1 station)")
print(f"  2. Tokuyama -> Okami Chuo (Main Line s49->s01):  {main_line_dist:.1f} km  ({ml_count} stations)")
print(f"  3. Okami Chuo -> Kamiya-cho (Loop s01->s05):    {loop_dist:.1f} km  ({loop_count} stations)")
print(f"  4. Kamiya-cho -> {best_iwashi_name} (Iwashi s01->s{best_iwashi_seq:02d}):  {iwashi_dist:.1f} km  ({iwashi_count} stations)")
print(f"  5. {best_iwashi_name} -> Hiryu-bashi (transfer):              ~{best_d:.1f} km")
print(f"  6. Hiryu-bashi -> Tobu Airport (Tobu s01->s03):  {tobu_dist:.1f} km  ({tobu_count} stations)")
print(f"\n  TOTAL DISTANCE: ~{total_dist + best_d:.0f} km")
print(f"  TOTAL STATIONS: ~{total_stations} stops")
print(f"  TRANSFERS: 3 (Okami Chuo, {best_iwashi_name}, Hiryu-bashi)")

# Travel time estimates
print(f"\n=== TRAVEL TIME ESTIMATES ===\n")

total_km = total_dist + best_d
total_stops = total_stations

# Local (all stops): 60km/h + 2 min/stop
local_min = total_km / 60 * 60 + total_stops * 2
print(f"  Local (all stops):")
print(f"    {total_km:.0f}km at 60km/h = {total_km/60*60:.0f} min")
print(f"    {total_stops} stops x 2 min = {total_stops*2} min")
print(f"    + 15 min transfers")
print(f"    TOTAL: {local_min + 15:.0f} min ({(local_min + 15)/60:.1f} hrs)")

# Rapid: 75km/h, skip ~60% of stations
rapid_stops = int(total_stops * 0.35)
rapid_min = total_km / 75 * 60 + rapid_stops * 1.5
print(f"\n  Rapid (skips small stations):")
print(f"    {total_km:.0f}km at 75km/h = {total_km/75*60:.0f} min")
print(f"    {rapid_stops} stops x 1.5 min = {rapid_stops*1.5:.0f} min")
print(f"    + 15 min transfers")
print(f"    TOTAL: {rapid_min + 15:.0f} min ({(rapid_min + 15)/60:.1f} hrs)")

# Limited Express: 90km/h, ~10 major stops
le_stops = 12  # major stations only
le_min = total_km / 90 * 60 + le_stops * 2
print(f"\n  Limited Express (major stations only):")
print(f"    {total_km:.0f}km at 90km/h = {total_km/90*60:.0f} min")
print(f"    {le_stops} stops x 2 min = {le_stops*2} min")
print(f"    + 15 min transfers")
print(f"    TOTAL: {le_min + 15:.0f} min ({(le_min + 15)/60:.1f} hrs)")

# New direct express (no transfers)
print(f"\n=== NEW DIRECT AIRPORT EXPRESS ===\n")
print(f"  Route: Hirao Airport -> Tokuyama -> Main Line -> Okami Chuo -> Iwashi Line -> Tobu Airport")
print(f"  Distance: ~{total_km:.0f}km")
print(f"  No transfers (dedicated through service)")
print(f"")

for speed in [90, 100, 110, 120]:
    for stops in [5, 8, 10]:
        t = total_km / speed * 60 + stops * 2
        print(f"  {speed}km/h, {stops} stops: {t:.0f} min ({t/60:.1f} hrs)")
    print()

# Suggested name for the limited express
print(f"=== SUGGESTED LIMITED EXPRESS NAME ===\n")
print(f"  Based on Okaiken mythology:")
print(f"  - 'Tetsu Ryu' (鉄龍) — Iron Dragon: connects the two airports, iron = railways, dragon = power/speed")
print(f"  - 'Tenryu' (天龍) — Heavenly Dragon: sky connection (airports) + dragon for the express")
print(f"  - 'Hiryu' (飛龍) — Flying Dragon: already a station name (Hiryu-bashi), so maybe not")
print(f"  - 'Amaterasu' (天照) — Sun Goddess: the supreme deity, fitting for a premier express")
print(f"  - 'Tenson' (天孫) — Divine Descendant: relates to the imperial mythos")
print(f"  - 'Kagu-tsuchi' (迦具土) — Fire God: fire = speed/power")
print(f"  - 'Raijin' (雷神) — Thunder God: speed and power")
print(f"  - 'Yatagarasu' (八咫烏) — Divine Crow: guidance, travel, flight — perfect for an airport express")
