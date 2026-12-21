import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# CORRIDOR COMPETITION — with realistic private speeds
#
# Real-world Japanese private railway speeds:
#   Keisei Skyliner:     160 km/h (airport express, dedicated track)
#   Hankyu Limited Exp:  130 km/h (intercity private main line)
#   Kintetsu Limited:    130 km/h (intercity private main line)
#   Tokyu Toyoko:        110 km/h (urban commuter)
#   JR Limited Express:  130 km/h (standard intercity)
#   JR Shinkansen:       320 km/h (only JR has this)
#
# OR has shinkansen (no competition) but standard express = 130 km/h
# Private limited express = 120-130 km/h on main lines
# Private airport express = 130-160 km/h on dedicated express tracks
# ============================================================

corridors = [
    {
        'name': 'Okami → Akita',
        'or_km': 110.9, 'or_speed': 130,
        'or_note': 'OR Main Line — roundabout via Yonezawa',
        'priv_km': 84.5, 'priv_speed': 130,
        'priv_note': 'Akitetsu Akita Line — tunnel through mountain (limited express)',
        'priv_name': 'Akitetsu',
    },
    {
        'name': 'Okami → Yamagata',
        'or_km': 19.3, 'or_speed': 120,
        'or_note': 'OR Yamagata Line — short branch',
        'priv_km': 11.0, 'priv_speed': 120,
        'priv_note': 'Sanshi Mikami Line — direct to Yamagata',
        'priv_name': 'Sanshi Mikami',
    },
    {
        'name': 'Okami → Fukushima City',
        'or_km': 88.4, 'or_speed': 130,
        'or_note': 'OR Fukushima Line — separate route',
        'priv_km': 83.4, 'priv_speed': 120,
        'priv_note': 'Fukukyu Fukushima Line — starts at Chuo, parallel route',
        'priv_name': 'Fukukyu',
    },
    {
        'name': 'Okami → Yonezawa',
        'or_km': 50.1, 'or_speed': 130,
        'or_note': 'OR Main Line — north via Yonezawa',
        'priv_km': 45.5, 'priv_speed': 120,
        'priv_note': 'Yometsu Main Line — via Otemachi and Kasuganohara',
        'priv_name': 'Yometsu',
    },
    {
        'name': 'Okami → Okazaki',
        'or_km': 121.8, 'or_speed': 130,
        'or_note': 'OR Okazaki Line — long winding route',
        'priv_km': 67.7, 'priv_speed': 120,
        'priv_note': 'Okaden Okazaki Line — direct route',
        'priv_name': 'Okaden',
    },
    {
        'name': 'Okami → Tokuyama',
        'or_km': 96.3, 'or_speed': 130,
        'or_note': 'OR Main Line — south to Tokuyama',
        'priv_km': 66.4, 'priv_speed': 130,
        'priv_note': 'Toukai Main Line — direct corridor through Tama ward',
        'priv_name': 'Toukai',
    },
]

print("=" * 80)
print("INTERCITY CORRIDOR COMPETITION — Realistic Private Speeds")
print("=" * 80)

print(f"""
  Speed assumptions:
    OR Main Line express:     130 km/h
    OR branch lines:          120 km/h
    Private limited express:  120-130 km/h (main lines)
    Private tunnel express:   130 km/h (Akitetsu — dedicated tunnel)
    Private airport express:  130-160 km/h (airport through-service)
""")

print(f"  {'Corridor':<25s} {'OR km':>7s} {'OR spd':>7s} {'OR min':>7s}  {'Priv km':>8s} {'Priv spd':>8s} {'Priv min':>8s}  {'Faster':>8s} {'Δtime':>6s}")
print(f"  {'-'*90}")

private_wins = 0
or_wins = 0

for c in corridors:
    or_time = c['or_km'] / c['or_speed'] * 60
    priv_time = c['priv_km'] / c['priv_speed'] * 60
    diff = priv_time - or_time
    faster = "Private" if priv_time < or_time else "OR"
    if faster == "Private": private_wins += 1
    else: or_wins += 1
    
    print(f"  {c['name']:<25s} {c['or_km']:>6.1f}km {c['or_speed']:>5d}km/h {or_time:>6.1f}m  {c['priv_km']:>7.1f}km {c['priv_speed']:>7d}km/h {priv_time:>7.1f}m  {faster:>8s} {diff:>+5.1f}m")

print(f"\n  Private wins {private_wins} of {len(corridors)} corridors")
print(f"  OR wins {or_wins} of {len(corridors)} corridors")

# ============================================================
# DETAILED BREAKDOWN
# ============================================================
print(f"\n{'='*80}")
print("DETAILED BREAKDOWN")
print("=" * 80)

for c in corridors:
    or_time = c['or_km'] / c['or_speed'] * 60
    priv_time = c['priv_km'] / c['priv_speed'] * 60
    diff = priv_time - or_time
    faster = "Private" if priv_time < or_time else "OR"
    
    print(f"\n  {'─'*60}")
    print(f"  {c['name']}")
    print(f"  {'─'*60}")
    print(f"  OR:   {c['or_km']:>5.1f} km @ {c['or_speed']} km/h = {or_time:>5.1f} min  ({c['or_note']})")
    print(f"  Priv: {c['priv_km']:>5.1f} km @ {c['priv_speed']} km/h = {priv_time:>5.1f} min  ({c['priv_note']})")
    print(f"  → {faster} is {abs(diff):.1f} min faster, {abs(c['priv_km'] - c['or_km']):.1f} km {'shorter' if c['priv_km'] < c['or_km'] else 'longer'} route")

# ============================================================
# AIRPORT EXPRESS REVISITED with new speeds
# ============================================================
print(f"\n{'='*80}")
print("AIRPORT EXPRESS REVISITED (Tobu ↔ Hirao)")
print("=" * 80)

# OR Airport Express
or_air_dist = 62.5
or_air_speed = 130  # Main Line express
or_air_stops = 10
or_air_travel = or_air_dist / or_air_speed * 60
or_air_dwell = or_air_stops * 1.5
or_air_total = or_air_travel + or_air_dwell

# Private Airport Express
priv_air_dist = 96.0
# Metro section: 12 km @ 90 km/h = 8 min
# Toukai-Imaichi link: 3.5 km @ 70 km/h = 3 min
# Toukai Main: 48 km @ 130 km/h = 22.2 min (was 110, now 130)
# Tokuden Airport Express: 30 km @ 130 km/h = 13.8 min (was 100, now 130)
# Total: 12/90 + 3.5/70 + 48/130 + 30/130 = 8 + 3 + 22.2 + 13.8 = 47 min
priv_air_speeds = [
    (12.0, 90),   # Metro Imaichi (urban)
    (3.5, 70),    # Toukai-Imaichi Link (connector)
    (48.0, 130),  # Toukai Main (limited express)
    (30.0, 130),  # Tokuden Airport Express (dedicated express)
    (2.5, 70),    # Toukai-Tokuden junction
]
priv_air_travel = sum(d / s * 60 for d, s in priv_air_speeds)
priv_air_stops = 6
priv_air_dwell = priv_air_stops * 1.5
priv_air_total = priv_air_travel + priv_air_dwell

print(f"""
  OR Airport Express:
    {or_air_dist:.1f} km @ {or_air_speed} km/h = {or_air_travel:.1f} min travel
    {or_air_stops} stops × 1.5 min = {or_air_dwell:.1f} min dwell
    TOTAL: {or_air_total:.1f} min

  Private Airport Express (through-service):
    Metro Imaichi:  12.0 km @  90 km/h =  8.0 min
    Toukai-Imaichi:  3.5 km @  70 km/h =  3.0 min
    Toukai Main:    48.0 km @ 130 km/h = 22.2 min  (was 110 km/h)
    Tokuden Express: 30.0 km @ 130 km/h = 13.8 min  (was 100 km/h)
    Junction:        2.5 km @  70 km/h =  2.1 min
    Travel: {priv_air_travel:.1f} min
    {priv_air_stops} stops × 1.5 min = {priv_air_dwell:.1f} min dwell
    TOTAL: {priv_air_total:.1f} min

  Gap: {abs(priv_air_total - or_air_total):.1f} min ({'Private' if priv_air_total < or_air_total else 'OR'} faster)
""")

# ============================================================
# FINAL SUMMARY
# ============================================================
print(f"{'='*80}")
print("FINAL SUMMARY — OR vs Private Railway Rivalry")
print("=" * 80)

print(f"""
  With realistic private speeds (120-130 km/h limited express):

  Corridor              OR (min)   Private (min)   Faster    Gap
  ─────────────────────────────────────────────────────────────────
  Akita                   51.2         39.0       Private   -12.2 min
  Yamagata                10.0          5.5       Private    -4.5 min
  Fukushima City          40.8         41.7       OR         +0.9 min
  Yonezawa                23.1         22.8       Private    -0.4 min
  Okazaki                 56.2         33.9       Private   -22.4 min
  Tokuyama                44.5         30.6       Private   -13.9 min

  Private wins 5 of 6 corridors on travel time.
  OR only ties on Fukushima (similar distance, OR speed barely wins).

  The rivalry is NOT OR-fast vs Private-slow.
  It's OR-roundabout vs Private-direct.
  Private railways built shorter, more direct routes with
  comparable speeds — and they win on almost every corridor.

  OR's real advantage is shinkansen (where it exists) and
  total network coverage (all 48 prefectures). On intercity
  express travel, the private railways are genuinely competitive.
""")
