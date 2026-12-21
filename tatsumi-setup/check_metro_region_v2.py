import sys
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg'
r = gpd.read_file(path)

# ============================================================
# RIDERSHIP BY PREFECTURE
# ============================================================
print("=" * 80)
print("RIDERSHIP BY PREFECTURE")
print("=" * 80)

pref_stats = {}
for pref in r['prefecture'].dropna().unique():
    pref = str(pref).strip()
    if not pref or pref == 'None':
        continue
    sub = r[r['prefecture'] == pref]
    daily = int(sub['daily_ridership'].sum())
    n_stations = len(sub)
    systems = sub['system'].value_counts().to_dict()
    catchment = int(sub['catchment_pop'].sum())
    pref_stats[pref] = {
        'daily': daily,
        'stations': n_stations,
        'systems': systems,
        'catchment': catchment,
    }

total_daily = sum(p['daily'] for p in pref_stats.values())
total_catchment = sum(p['catchment'] for p in pref_stats.values())

print(f"\n  {'Prefecture':<25s} {'Daily':>12s} {'Stations':>8s} {'Catchment':>12s} {'%':>6s}")
print(f"  {'-'*70}")
for pref, data in sorted(pref_stats.items(), key=lambda x: x[1]['daily'], reverse=True):
    pct = data['daily'] / total_daily * 100
    print(f"  {pref:<25s} {data['daily']:>12,} {data['stations']:>8d} {data['catchment']:>12,} {pct:>5.1f}%")

print(f"\n  {'TOTAL':<25s} {total_daily:>12,} {sum(p['stations'] for p in pref_stats.values()):>8d} {total_catchment:>12,}")

# ============================================================
# METROPOLITAN REGION
# ============================================================
# In real Japan, Tokyo metro area = Tokyo + Kanagawa + Saitama + Chiba + Ibaraki
# = ~37 million people, ~40M daily rail trips
# 
# In Okaiken, the Okami metro region would be:
# Okami Metropolis + surrounding prefectures served by the Okami rail network
# 
# The key question: which prefectures are part of the commuter belt?
# - Okami Metropolis: core city
# - Yamagata: 19.3 km from Chuo (closest, definitely commuter belt)
# - Yonezawa: 50 km (probably commuter belt)
# - Akita: 84.5 km private / 110.9 km OR (intercity, but has private rail)
# - Fukushima: 83.4 km private (intercity)
# - Tokuyama: 66.4 km private (intercity)
# - Okazaki: 67.7 km private (intercity)
# - Hirogawa, Iwate, Miyagi: probably intercity/outer

# Let's define the metro region as Okami Metropolis + all prefectures
# that have rail service (since the entire network radiates from Okami)
print(f"\n{'='*80}")
print("METROPOLITAN REGION ESTIMATES")
print("=" * 80)

# Option 1: Okami Metropolis only
opt1_pop = pref_stats.get('Okami Metropolis', {}).get('catchment', 0)
opt1_daily = pref_stats.get('Okami Metropolis', {}).get('daily', 0)
print(f"\n  Option 1: Okami Metropolis only")
print(f"    Population (catchment): {opt1_pop:,}")
print(f"    Daily ridership: {opt1_daily:,}")
print(f"    Trips/capita: {opt1_daily/opt1_pop:.2f}" if opt1_pop > 0 else "")

# Option 2: Okami Metropolis + adjacent prefectures (commuter belt)
# Yamagata, Yonezawa are close enough to be commuter belt
commuter_prefs = ['Okami Metropolis', 'Yamagata Prefecture', 'Yonezawa Prefecture']
opt2_pop = sum(pref_stats.get(p, {}).get('catchment', 0) for p in commuter_prefs)
opt2_daily = sum(pref_stats.get(p, {}).get('daily', 0) for p in commuter_prefs)
print(f"\n  Option 2: Okami + Yamagata + Yonezawa (close commuter belt)")
print(f"    Population (catchment): {opt2_pop:,}")
print(f"    Daily ridership: {opt2_daily:,}")
print(f"    Trips/capita: {opt2_daily/opt2_pop:.2f}" if opt2_pop > 0 else "")

# Option 3: All prefectures (full rail network service area)
opt3_pop = total_catchment
opt3_daily = total_daily
print(f"\n  Option 3: All prefectures (full network service area)")
print(f"    Population (catchment): {opt3_pop:,}")
print(f"    Daily ridership: {opt3_daily:,}")
print(f"    Trips/capita: {opt3_daily/opt3_pop:.2f}" if opt3_pop > 0 else "")

# Option 4: Okami + all prefectures with private rail (commuter + intercity)
priv_prefs = [p for p, d in pref_stats.items() if 'Private' in d.get('systems', {})]
opt4_pop = sum(pref_stats.get(p, {}).get('catchment', 0) for p in priv_prefs)
opt4_daily = sum(pref_stats.get(p, {}).get('daily', 0) for p in priv_prefs)
print(f"\n  Option 4: Prefectures with private rail service")
print(f"    Prefectures: {priv_prefs}")
print(f"    Population (catchment): {opt4_pop:,}")
print(f"    Daily ridership: {opt4_daily:,}")
print(f"    Trips/capita: {opt4_daily/opt4_pop:.2f}" if opt4_pop > 0 else "")

# ============================================================
# COMPARISON TO REAL WORLD
# ============================================================
print(f"\n{'='*80}")
print("COMPARISON TO REAL-WORLD METROPOLITAN AREAS")
print("=" * 80)

tokyo_pop = 37_400_000
tokyo_daily = 40_000_000
osaka_pop = 19_000_000
osaka_daily = 10_000_000  # approximate

print(f"\n  {'Region':<35s} {'Pop':>12s} {'Daily rail':>12s} {'Trips/cap':>10s}")
print(f"  {'-'*75}")
print(f"  {'Tokyo Metro Area (real)':<35s} {tokyo_pop:>12,} {tokyo_daily:>12,} {tokyo_daily/tokyo_pop:>9.2f}")
print(f"  {'Osaka Metro Area (real)':<35s} {osaka_pop:>12,} {osaka_daily:>12,} {osaka_daily/osaka_pop:>9.2f}")
print(f"  {'Okami Metropolis only':<35s} {opt1_pop:>12,} {opt1_daily:>12,} {opt1_daily/opt1_pop:>9.2f}" if opt1_pop > 0 else "")
print(f"  {'Okami + Yamagata + Yonezawa':<35s} {opt2_pop:>12,} {opt2_daily:>12,} {opt2_daily/opt2_pop:>9.2f}" if opt2_pop > 0 else "")
print(f"  {'All prefectures (full network)':<35s} {opt3_pop:>12,} {opt3_daily:>12,} {opt3_daily/opt3_pop:>9.2f}" if opt3_pop > 0 else "")
print(f"  {'Prefectures with private rail':<35s} {opt4_pop:>12,} {opt4_daily:>12,} {opt4_daily/opt4_pop:>9.2f}" if opt4_pop > 0 else "")

# ============================================================
# STATION-LEVEL CHECK (Okami Chuo vs Shinjuku)
# ============================================================
print(f"\n{'='*80}")
print("STATION-LEVEL CHECK")
print("=" * 80)

# Okami Chuo
chuo = r[r['name'] == 'Okami Chuo']
chuo_daily_total = int(chuo['daily_ridership'].sum())
chuo_pop = opt3_pop  # full network catchment

shinjuku_daily = 3_190_000
shinjuku_pop = tokyo_pop

print(f"\n  Okami Chuo: {chuo_daily_total:,} daily")
print(f"    vs metro region pop {chuo_pop:,}: {chuo_daily_total/chuo_pop:.4f} trips/capita")
print(f"  Shinjuku:   {shinjuku_daily:,} daily")
print(f"    vs metro region pop {shinjuku_pop:,}: {shinjuku_daily/shinjuku_pop:.4f} trips/capita")
print(f"  Ratio: {chuo_daily_total/chuo_pop / (shinjuku_daily/shinjuku_pop):.1f}x")
