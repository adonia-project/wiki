import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

def get_station(line_name, seq):
    for _, row in stations.iterrows():
        if str(row.get('line_name', '')).strip() == line_name and int(row.get('sequence', 0)) == seq:
            return row
    return None

def dist_km_pt(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# CORRECT ROUTE:
# 1. Hirao Airport -> Hikari (Airport Line connects to Main Line at Hikari s40)
# 2. Hikari -> Okami Chuo (Main Line s40 -> s01)
# 3. Okami Chuo -> Kamiya-cho (Loop s01 -> s05) -> Iwashi Line
# 4. Kamiya-cho -> Imaichi-Meimon (Iwashi s01 -> s04)
# 5. Imaichi-Meimon -> Eikou-cho (Iwashi s04 -> s06)
# 6. Eikou-cho -> Hiryu-bashi (Tobu s01) -> Tobu Airport (Tobu s03)

hirao = get_station('OR Tokuyama Hirao Airport Line', 1)
hikari = get_station('OR Main Line', 40)
okami_chuo_ml = get_station('OR Main Line', 1)
okami_chuo_loop = get_station('OR Okami Loop Line', 1)
kamiya_loop = get_station('OR Okami Loop Line', 5)
kamiya_iwashi = get_station('OR Iwashi Line', 1)
imaichi = get_station('OR Iwashi Line', 4)
eikou = get_station('OR Iwashi Line', 6)
hiryu = get_station('OR Okami-Tobu Line', 1)
tobu_airport = get_station('OR Okami-Tobu Line', 3)

# 1. Hirao Airport -> Hikari
d1 = dist_km_pt(hirao.geometry, hikari.geometry)

# 2. Hikari -> Okami Chuo (Main Line s40 -> s01)
d2 = abs(float(hikari.get('dist_from_chuo_km')) - float(okami_chuo_ml.get('dist_from_chuo_km')))

# Count Main Line stations from s01 to s40
ml_count = 0
for _, row in stations.iterrows():
    if str(row.get('line_name', '')).strip() == 'OR Main Line':
        seq = int(row.get('sequence', 0))
        if 1 <= seq <= 40:
            ml_count += 1

# 3. Okami Chuo -> Kamiya-cho (Loop)
d3 = abs(float(kamiya_loop.get('dist_from_chuo_km')) - float(okami_chuo_loop.get('dist_from_chuo_km')))

# 4. Kamiya-cho -> Imaichi-Meimon (Iwashi s01 -> s04)
d4 = abs(float(imaichi.get('dist_from_chuo_km')) - float(kamiya_iwashi.get('dist_from_chuo_km')))

# 5. Imaichi-Meimon -> Eikou-cho (Iwashi s04 -> s06)
d5 = abs(float(eikou.get('dist_from_chuo_km')) - float(imaichi.get('dist_from_chuo_km')))

# 6. Eikou-cho -> Hiryu-bashi (transfer)
d6 = dist_km_pt(eikou.geometry, hiryu.geometry)

# 7. Hiryu-bashi -> Tobu Airport (Tobu Line)
d7 = abs(float(tobu_airport.get('dist_from_chuo_km')) - float(hiryu.get('dist_from_chuo_km')))

total = d1 + d2 + d3 + d4 + d5 + d6 + d7

# Count Iwashi stations from s01 to s06
iwashi_count = 0
for _, row in stations.iterrows():
    if str(row.get('line_name', '')).strip() == 'OR Iwashi Line':
        seq = int(row.get('sequence', 0))
        if 1 <= seq <= 6:
            iwashi_count += 1

# Count Loop stations s01 to s05
loop_count = 5

# Count Tobu stations
tobu_count = 3

total_stops_all = 1 + ml_count + loop_count + iwashi_count + tobu_count

print("=== CORRECTED ROUTE: HIRAO AIRPORT -> TOBU AIRPORT ===\n")
print(f"  1. Hirao Airport -> Hikari (Airport Line):          {d1:5.1f} km  (1 station)")
print(f"  2. Hikari -> Okami Chuo (Main Line s40->s01):      {d2:5.1f} km  ({ml_count} stations)")
print(f"  3. Okami Chuo -> Kamiya-cho (Loop s01->s05):       {d3:5.1f} km  ({loop_count} stations)")
print(f"  4. Kamiya-cho -> Imaichi-Meimon (Iwashi s01->s04): {d4:5.1f} km  ({iwashi_count} stations)")
print(f"  5. Imaichi-Meimon -> Eikou-cho (Iwashi s04->s06):  {d5:5.1f} km  (3 stations)")
print(f"  6. Eikou-cho -> Hiryu-bashi (transfer):            {d6:5.1f} km")
print(f"  7. Hiryu-bashi -> Tobu Airport (Tobu s01->s03):    {d7:5.1f} km  ({tobu_count} stations)")
print(f"\n  TOTAL DISTANCE: ~{total:.0f} km")
print(f"  TOTAL STOPS (local): ~{total_stops_all}")
print(f"  TRANSFERS: 3 (Okami Chuo, Eikou-cho/Hiryu-bashi)")

# Travel times
print(f"\n=== TRAVEL TIME ESTIMATES ===\n")

# Local: 60km/h, 2 min/stop, 3 transfers x 5 min
local = total / 60 * 60 + total_stops_all * 2 + 15
print(f"  Local (all stops, 60km/h):")
print(f"    Travel: {total/60*60:.0f} min + Dwell: {total_stops_all*2} min + Transfers: 15 min")
print(f"    TOTAL: {local:.0f} min ({local/60:.1f} hrs)")

# Rapid: 75km/h, skip small stations, ~35% of stops
rapid_stops = int(total_stops_all * 0.35)
rapid = total / 75 * 60 + rapid_stops * 1.5 + 15
print(f"\n  Rapid (75km/h, {rapid_stops} stops):")
print(f"    Travel: {total/75*60:.0f} min + Dwell: {rapid_stops*1.5:.0f} min + Transfers: 15 min")
print(f"    TOTAL: {rapid:.0f} min ({rapid/60:.1f} hrs)")

# Limited Express: 90km/h, major stops only
# Carl's suggested stops: Hirao Airport, Hikari, Okami Chuo, Imaichi-Meimon, Eikou-cho, Tobu Airport
le_stops = 6  # the stops Carl mentioned
le = total / 90 * 60 + le_stops * 2 + 15
print(f"\n  Limited Express (90km/h, {le_stops} stops):")
print(f"    Stops: Hirao Airport -> Hikari -> Okami Chuo -> Imaichi-Meimon -> Eikou-cho -> Tobu Airport")
print(f"    Travel: {total/90*60:.0f} min + Dwell: {le_stops*2} min + Transfers: 15 min")
print(f"    TOTAL: {le:.0f} min ({le/60:.1f} hrs)")

# Direct Yatagarasu Express (no transfers, through service)
print(f"\n=== YATAGARASU (八咫烏) — DIRECT AIRPORT EXPRESS ===\n")
print(f"  No transfers — through service on shared track")
print(f"  Distance: ~{total:.0f}km")
print(f"  Stops: Hirao Airport -> Hikari -> Okami Chuo -> Imaichi-Meimon -> Eikou-cho -> Tobu Airport")
print()

for speed in [90, 100, 110, 120]:
    for stops in [5, 6, 8]:
        t = total / speed * 60 + stops * 2
        print(f"  {speed}km/h, {stops} stops: {t:.0f} min ({t/60:.1f} hrs)")
    print()
