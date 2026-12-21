import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# AIRPORT EXPRESS SIMULATION v5 — City-hub stops only
# Tobu Airport ↔ Hirao Airport
#
# Stops: only major hubs within Okami city
#   OR: 4 stops (Airport → Chuo → Minami Okami → Airport)
#   Private: 6 stops (T1 → T2 → Kawabata Mon → Asahimachi Chuo → Tamade → Airport)
# ============================================================

# ============================================================
# OR AIRPORT EXPRESS
# ============================================================
print("=" * 80)
print("OR AIRPORT EXPRESS  「とぶエクスプレス」")
print("  Okami Railways (OR) — Single operator")
print("  Okami Tobu Airport → Tokuyama Hirao Airport")
print("=" * 80)

or_stops = [
    ("Okami-Tobu Airport",        0.0, 100, "ORIGIN"),
    ("Okami Chuo",               10.8, 130, "7 lines, 450K daily, shinkansen"),
    ("Minami Okami",             18.3, 130, "5 lines, 300K daily, shinkansen"),
    ("Hirao Airport",            62.5, 100, "DEST (diverges at ~52km, bypasses Tokuyama)"),
]

print(f"\n  Stop pattern ({len(or_stops)} stops):")
for i, (name, km, speed, note) in enumerate(or_stops):
    tag = "●" if i == 0 or i == len(or_stops)-1 else "○"
    print(f"    {tag} {name:<25s} {km:>5.1f} km    {note}")

print(f"\n  Segment breakdown:")
or_dist = 0; or_time = 0
print(f"    {'Segment':<50s} {'Dist':>5s} {'Spd':>5s} {'Time':>5s}")
print(f"    {'-'*70}")
for i in range(len(or_stops)-1):
    a, ka, _, _ = or_stops[i]; b, kb, sp, _ = or_stops[i+1]
    d = kb - ka; t = d / sp * 60
    or_dist += d; or_time += t
    print(f"    {a+' → '+b:<50s} {d:>4.1f}km {sp:>4d}km/h {t:>4.1f}m")

or_dwell = len(or_stops) * 1.5
or_total = or_time + or_dwell
print(f"    {'-'*70}")
print(f"    {'Travel':<50s} {or_dist:>4.1f}km       {or_time:>4.1f}m")
print(f"    {'Dwell ('+str(len(or_stops))+' stops × 1.5 min)':<50s}              {or_dwell:>4.1f}m")
print(f"    {'TOTAL':<50s} {or_dist:>4.1f}km       {or_total:>4.1f}m")
print(f"    Average speed: {or_dist/or_time*60:.0f} km/h")

# ============================================================
# PRIVATE AIRPORT EXPRESS
# ============================================================
print("\n" + "=" * 80)
print("PRIVATE AIRPORT EXPRESS  「ひらいエクスプレス」")
print("  Through-service: Okami Metro → Toukai Railway → Tokuden Railway")
print("  Okami Tobu Airport → Tokuyama Hirao Airport")
print("=" * 80)

priv_stops = [
    ("Okami-Tobu Airport (T1)",   0.0,  80, "ORIGIN"),
    ("Okami-Tobu Airport (T2)",   0.8,  90, "Terminal 2"),
    ("Kawabata Mon",             11.5,  90, "2 lines, 73K daily (Imaichi hub)"),
    ("Asahimachi Chuo",          14.5,  70, "City center — main boarding (like Ueno)"),
    ("Tamade",                   18.0, 110, "3 lines, 85K daily (Toukai junction)"),
    ("Hirao Airport",            96.0, 100, "DEST — Tokuden Airport Express"),
]

print(f"\n  Stop pattern ({len(priv_stops)} stops):")
for i, (name, km, speed, note) in enumerate(priv_stops):
    tag = "●" if i == 0 or i == len(priv_stops)-1 else "○"
    print(f"    {tag} {name:<30s} {km:>5.1f} km    {note}")

print(f"\n  Segment breakdown:")
priv_dist = 0; priv_time = 0
print(f"    {'Segment':<50s} {'Dist':>5s} {'Spd':>5s} {'Time':>5s}")
print(f"    {'-'*70}")
for i in range(len(priv_stops)-1):
    a, ka, _, _ = priv_stops[i]; b, kb, sp, _ = priv_stops[i+1]
    d = kb - ka; t = d / sp * 60
    priv_dist += d; priv_time += t
    print(f"    {a+' → '+b:<50s} {d:>4.1f}km {sp:>4d}km/h {t:>4.1f}m")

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
  │ Stops                  4                   6                    │
  │ Route distance      {or_dist:>5.1f} km          {priv_dist:>5.1f} km               │
  │ Travel time         {or_time:>5.1f} min          {priv_time:>5.1f} min               │
  │ Dwell time          {or_dwell:>5.1f} min          {priv_dwell:>5.1f} min               │
  │ Total time          {or_total:>5.1f} min          {priv_total:>5.1f} min               │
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
        od = hour * 60 + minute; oa = od + or_total
        pd = od + 15; pa = pd + priv_total
        print(f"  {hour:02d}:{minute:02d}       {int(oa//60):02d}:{int(oa%60):02d} ({or_total:>4.0f}m)    {int(pa//60):02d}:{int(pa%60):02d} ({priv_total:>4.0f}m)")

# ============================================================
# REAL-WORLD BENCHMARK
# ============================================================
print("\n  --- REAL-WORLD BENCHMARK ---\n")
print(f"  Keisei Skyliner (Ueno → Narita):    ~58 min,  51 km, 4 stops")
print(f"  JR Narita Express (Tokyo → Narita): ~60 min,  79 km, ~5 stops")
print(f"  OR Tobu Express:                     {or_total:>4.0f} min, {or_dist:>4.0f} km, {len(or_stops)} stops")
print(f"  Private Hirao Express:               {priv_total:>4.0f} min, {priv_dist:>4.0f} km, {len(priv_stops)} stops")
print(f"  (OR ↔ Private = JR ↔ Keisei parallel)")
