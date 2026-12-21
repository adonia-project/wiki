import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# AIRPORT EXPRESS SIMULATION v7
# OR: convenient, stops at every city hub on the Main Line
# Private: serves Tama ward (OR doesn't) + city center + Toukai corridor
# ============================================================

# ============================================================
# OR AIRPORT EXPRESS — same as v6
# ============================================================
print("=" * 80)
print("OR AIRPORT EXPRESS  「とぶエクスプレス」")
print("  Okami Railways (OR) — Single operator")
print("  Okami Tobu Airport → Tokuyama Hirao Airport")
print("=" * 80)

or_stops = [
    ("Okami-Tobu Airport",        0.0, 100, "ORIGIN"),
    ("Okami Chuo",               10.8, 130, "7 lines, 450K, shinkansen"),
    ("Hozumi-Oiwake",            12.3, 130, "2 lines, 132K"),
    ("Motomachi",                13.3, 130, "3 lines, 189K"),
    ("Kairyugawa",               14.9, 130, "3 lines, 180K"),
    ("Minami Isaniwa",           16.7, 130, "3 lines, 166K"),
    ("Minami Okami",             18.3, 130, "5 lines, 300K, shinkansen"),
    ("Tobeguchi",                19.8, 130, "3 lines, 108K"),
    ("Okami-Tobe",               26.3, 130, "2 lines, 155K, shinkansen"),
    ("Hirao Airport",            62.5, 100, "DEST (express run, diverges at ~52km)"),
]

print(f"\n  Stop pattern ({len(or_stops)} stops — every city hub on Main Line):")
for i, (name, km, speed, note) in enumerate(or_stops):
    tag = "●" if i == 0 or i == len(or_stops)-1 else "○"
    print(f"    {tag} {name:<25s} {km:>5.1f} km    {note}")

or_dist = 0; or_time = 0
for i in range(len(or_stops)-1):
    a, ka, _, _ = or_stops[i]; b, kb, sp, _ = or_stops[i+1]
    d = kb - ka; t = d / sp * 60
    or_dist += d; or_time += t

or_dwell = len(or_stops) * 1.5
or_total = or_time + or_dwell
print(f"\n  Travel: {or_dist:.1f} km, {or_time:.1f} min | Dwell: {or_dwell:.1f} min | TOTAL: {or_total:.1f} min")
print(f"  Average speed: {or_dist/or_time*60:.0f} km/h")

# ============================================================
# PRIVATE AIRPORT EXPRESS — now with Tama ward stop
# Imaichi line goes through Tama ward (Kachidoki, Tatsumi — 5-line hubs, 116K each)
# OR doesn't serve Tama ward at all — this is the private's unique catchment
# ============================================================
print("\n" + "=" * 80)
print("PRIVATE AIRPORT EXPRESS  「ひらいエクスプレス」")
print("  Through-service: Okami Metro → Toukai Railway → Tokuden Railway")
print("  Okami Tobu Airport → Tokuyama Hirao Airport")
print("=" * 80)

priv_stops = [
    ("Okami-Tobu Airport (T1)",   0.0,  80, "ORIGIN"),
    ("Okami-Tobu Airport (T2)",   0.8,  90, "Terminal 2"),
    ("Asahimachi Chuo",          12.0,  90, "City center (near OR Chuo — secondary stop)"),
    ("Tatsumi",                  16.0,  90, "Tama ward — 5 Metro lines, 116K daily (OR doesn't serve Tama!)"),
    ("Tamade",                   20.0, 110, "Toukai junction — 3 lines, 85K (Tama area)"),
    ("Hirao Airport",            96.0, 100, "DEST — express run via Toukai + Tokuden"),
]

print(f"\n  Stop pattern ({len(priv_stops)} stops — Tama ward + city center + Toukai):")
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
    tag = "express" if d > 30 else ""
    print(f"    {a+' → '+b:<50s} {d:>4.1f}km {sp:>4d}km/h {t:>4.1f}m {tag}")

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
  │ Stops                 {len(or_stops):>2d}                    {len(priv_stops):>2d}                    │
  │ City stops             {len(or_stops)-2:>2d}                    {len(priv_stops)-2:>2d}                    │
  │ Route distance      {or_dist:>5.1f} km          {priv_dist:>5.1f} km               │
  │ Travel time         {or_time:>5.1f} min          {priv_time:>5.1f} min               │
  │ Dwell time          {or_dwell:>5.1f} min          {priv_dwell:>5.1f} min               │
  │ Total time          {or_total:>5.1f} min          {priv_total:>5.1f} min               │
  │ Average speed      {or_dist/or_time*60:>5.0f} km/h          {priv_dist/priv_time*60:>5.0f} km/h               │
  └──────────────────────────────────────────────────────────────────┘
""")

diff = priv_total - or_total
print(f"  OR Express is {diff:.0f} min faster — despite stopping at {len(or_stops)-2} city hubs vs {len(priv_stops)-2}")
print()
print(f"  OR strategy:   Convenient — stops at every Main Line hub, still faster")
print(f"                  Catchment: Chuo, Motomachi, Kairyugawa, Minami Isaniwa,")
print(f"                             Minami Okami, Tobeguchi, Okami-Tobe")
print()
print(f"  Private strategy: Different catchment — Tama ward + city center + Toukai")
print(f"                  Catchment: Asahimachi Chuo (city center),")
print(f"                             Tatsumi (Tama ward — 5 lines, 116K, OR doesn't serve),")
print(f"                             Tamade (Toukai corridor — 3 lines, 85K)")
print()
print(f"  Key: Tatsumi (Tama ward) is the private's unique edge.")
print(f"       Tama is the densest ward in Okami — OR has no stations there.")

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

print("\n  --- REAL-WORLD BENCHMARK ---\n")
print(f"  JR Narita Express (Tokyo → Narita): ~60 min,  79 km, ~9 stops")
print(f"  Keisei Skyliner (Ueno → Narita):    ~58 min,  51 km,  4 stops")
print(f"  OR Tobu Express:                     {or_total:>4.0f} min, {or_dist:>4.0f} km, {len(or_stops)} stops")
print(f"  Private Hirao Express:               {priv_total:>4.0f} min, {priv_dist:>4.0f} km, {len(priv_stops)} stops")
print(f"  (OR = JR N'EX — many stops, still fast")
print(f"   Private = Skyliner — serves different catchment (Tama ward))")
