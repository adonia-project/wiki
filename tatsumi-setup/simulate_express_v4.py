import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# AIRPORT EXPRESS SIMULATION v4 — Hub-based stop patterns
# Tobu Airport ↔ Hirao Airport
#
# Stop selection: only stations with 3+ lines, shinkansen,
# or daily ridership > 100K (the actual hubs from ridership data)
# ============================================================

# ============================================================
# OR AIRPORT EXPRESS
# Route: Tobu Airport → Okami-Tobu Line → Iwashi (short) →
#        OR Main Line south → diverge before Tokuyama → Hirao Airport
#
# Hub stops (from ridership data):
#   Okami Chuo:     450K daily, 7 lines, shinkansen
#   Minami Okami:   300K daily, 5 lines, shinkansen
#   Motomachi:      189K daily, 3 lines
#   Okami-Tobe:     155K daily, 2 lines, shinkansen
#   Yonezawa:        83K daily, 3 lines
# ============================================================

print("=" * 80)
print("OR AIRPORT EXPRESS  「とぶエクスプレス」")
print("  Okami Railways (OR) — Single operator")
print("  Okami Tobu Airport → Tokuyama Hirao Airport")
print("=" * 80)

or_stops = [
    # (name, cumulative_km, speed_to_next, note)
    ("Okami-Tobu Airport",        0.0, 100, "ORIGIN — airport branch"),
    ("Okami Chuo",               10.8, 130, "7 lines, 450K daily, shinkansen"),
    ("Minami Okami",             18.3, 130, "5 lines, 300K daily, shinkansen"),
    ("Motomachi",                21.0, 130, "3 lines, 189K daily"),
    ("Okami-Tobe",               26.3, 130, "2 lines, 155K daily, shinkansen"),
    ("Yonezawa",                 46.5, 130, "3 lines, 83K daily"),
    ("Hirao Airport",            62.5, 100, "DEST — airport branch (diverges at ~52km)"),
]

print(f"\n  Stop pattern ({len(or_stops)} stops):")
for i, (name, km, speed, note) in enumerate(or_stops):
    tag = "●" if i == 0 or i == len(or_stops)-1 else "○"
    print(f"    {tag} {name:<25s} {km:>5.1f} km    {note}")

print(f"\n  Segment breakdown:")
or_dist = 0
or_time = 0
print(f"    {'Segment':<50s} {'Dist':>5s} {'Spd':>5s} {'Time':>5s}")
print(f"    {'-'*70}")
for i in range(len(or_stops)-1):
    name_a, km_a, _, _ = or_stops[i]
    name_b, km_b, speed, _ = or_stops[i+1]
    d = km_b - km_a
    t = d / speed * 60
    or_dist += d
    or_time += t
    print(f"    {name_a+' → '+name_b:<50s} {d:>4.1f}km {speed:>4d}km/h {t:>4.1f}m")

or_dwell = len(or_stops) * 1.5
or_total = or_time + or_dwell
print(f"    {'-'*70}")
print(f"    {'Travel':<50s} {or_dist:>4.1f}km       {or_time:>4.1f}m")
print(f"    {'Dwell ('+str(len(or_stops))+' stops × 1.5 min)':<50s}              {or_dwell:>4.1f}m")
print(f"    {'TOTAL':<50s} {or_dist:>4.1f}km       {or_total:>4.1f}m")
print(f"    Average speed: {or_dist/or_time*60:.0f} km/h")

# ============================================================
# PRIVATE AIRPORT EXPRESS
# Route: Tobu Airport T1/T2 → Metro Imaichi (express) →
#        Toukai-Imaichi Rail Link → Toukai Main Line (express) →
#        Tokuden Airport Express → Hirao Airport
#
# Hub stops (from ridership data):
#   Kawabata Mon:    73K daily, 2 lines (Imaichi line hub)
#   Asahimachi Chuo: city center (like Ueno — main boarding point)
#   Tamade:          85K daily, 3 lines (Toukai junction)
#   Tachikawa:       15K daily, 2 lines (Toukai/Tokuden junction)
# ============================================================

print("\n" + "=" * 80)
print("PRIVATE AIRPORT EXPRESS  「ひらいエクスプレス」")
print("  Through-service: Okami Metro → Toukai Railway → Tokuden Railway")
print("  Okami Tobu Airport → Tokuyama Hirao Airport")
print("=" * 80)

priv_stops = [
    # (name, cumulative_km, speed_to_next, note)
    ("Okami-Tobu Airport (T1)",   0.0,  80, "ORIGIN — airport terminal"),
    ("Okami-Tobu Airport (T2)",   0.8,  90, "airport terminal 2"),
    ("Kawabata Mon",             11.5,  90, "2 lines, 73K daily (Imaichi hub)"),
    ("Asahimachi Chuo",          14.5,  70, "City center — main boarding (like Ueno)"),
    ("Tamade",                   18.0, 110, "3 lines, 85K daily (Toukai junction)"),
    ("Tachikawa",                66.0, 110, "2 lines, 15K daily (Toukai/Tokuden junction)"),
    ("Hirao Airport",            96.0, 100, "DEST — Tokuden Airport Express"),
]

print(f"\n  Stop pattern ({len(priv_stops)} stops):")
for i, (name, km, speed, note) in enumerate(priv_stops):
    tag = "●" if i == 0 or i == len(priv_stops)-1 else "○"
    print(f"    {tag} {name:<30s} {km:>5.1f} km    {note}")

print(f"\n  Segment breakdown:")
priv_dist = 0
priv_time = 0
print(f"    {'Segment':<50s} {'Dist':>5s} {'Spd':>5s} {'Time':>5s}")
print(f"    {'-'*70}")
for i in range(len(priv_stops)-1):
    name_a, km_a, _, _ = priv_stops[i]
    name_b, km_b, speed, _ = priv_stops[i+1]
    d = km_b - km_a
    t = d / speed * 60
    priv_dist += d
    priv_time += t
    print(f"    {name_a+' → '+name_b:<50s} {d:>4.1f}km {speed:>4d}km/h {t:>4.1f}m")

priv_dwell = len(priv_stops) * 1.5
priv_total = priv_time + priv_dwell
print(f"    {'-'*70}")
print(f"    {'Travel':<50s} {priv_dist:>4.1f}km       {priv_time:>4.1f}m")
print(f"    {'Dwell ('+str(len(priv_stops))+' stops × 1.5 min)':<50s}              {priv_dwell:>4.1f}m")
print(f"    {'TOTAL':<50s} {priv_dist:>4.1f}km       {priv_total:>4.1f}m")
print(f"    Average speed: {priv_dist/priv_time*60:.0f} km/h")

# ============================================================
# COMPARISON
# ============================================================
print("\n" + "=" * 80)
print("COMPARISON")
print("=" * 80)

print(f"""
  ┌──────────────────────────────────────────────────────────────────┐
  │                        OR Express     Private Express            │
  ├──────────────────────────────────────────────────────────────────┤
  │ Service name       とぶエクスプレス     ひらいエクスプレス        │
  │ Operator           OR (single)        Metro→Toukai→Tokuden     │
  │ Stops                  7                   7                    │
  │ Route distance     {or_dist:>5.1f} km          {priv_dist:>5.1f} km               │
  │ Travel time        {or_time:>5.1f} min          {priv_time:>5.1f} min               │
  │ Dwell time         {or_dwell:>5.1f} min          {priv_dwell:>5.1f} min               │
  │ Total time         {or_total:>5.1f} min          {priv_total:>5.1f} min               │
  │ Average speed      {or_dist/or_time*60:>5.0f} km/h          {priv_dist/priv_time*60:>5.0f} km/h               │
  └──────────────────────────────────────────────────────────────────┘
""")

diff = priv_total - or_total
print(f"  OR Express is {diff:.0f} min faster")
print(f"  Route difference: {priv_dist - or_dist:.1f} km longer for Private")

# ============================================================
# TIMETABLE
# ============================================================
print("\n  --- TIMETABLE (06:00 - 10:00) ---\n")
print(f"  {'Departure':>10s}  {'OR Express':>15s}  {'Private Express':>15s}")
print(f"  {'-'*48}")

for hour in range(6, 10):
    for minute in [0, 30]:
        or_dep = hour * 60 + minute
        or_arr = or_dep + or_total
        priv_dep = or_dep + 15  # offset 15 min
        priv_arr = priv_dep + priv_total
        print(f"  {hour:02d}:{minute:02d}       {int(or_arr//60):02d}:{int(or_arr%60):02d} ({or_total:>4.0f}m)    {int(priv_arr//60):02d}:{int(priv_arr%60):02d} ({priv_total:>4.0f}m)")

# ============================================================
# REAL-WORLD BENCHMARK
# ============================================================
print("\n  --- REAL-WORLD BENCHMARK ---\n")
print(f"  Keisei Skyliner (Ueno → Narita):   ~58 min,  51 km, 4 stops")
print(f"  JR Narita Express (Tokyo → Narita): ~60 min,  79 km, ~5 stops")
print(f"  OR Tobu Express:                    {or_total:>4.0f} min, {or_dist:>4.0f} km, {len(or_stops)} stops")
print(f"  Private Hirao Express:              {priv_total:>4.0f} min, {priv_dist:>4.0f} km, {len(priv_stops)} stops")
print(f"  (OR ↔ Private = JR ↔ Keisei parallel)")
