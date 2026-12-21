import sys
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
r = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

# ============================================================
# REAL-WORLD BENCHMARKS (from Wikipedia, 2023-2024)
# ============================================================
real_world = {
    'Shinjuku (Tokyo)': {'annual_m': 1163.7, 'daily': 3_190_000, 'city_pop': 37_400_000},
    'Shibuya (Tokyo)': {'annual_m': 1023.3, 'daily': 2_803_000, 'city_pop': 37_400_000},
    'Ikebukuro (Tokyo)': {'annual_m': 842.5, 'daily': 2_308_000, 'city_pop': 37_400_000},
    'Osaka/Umeda (Osaka)': {'annual_m': 750.4, 'daily': 2_056_000, 'city_pop': 19_000_000},
    'Yokohama (Yokohama)': {'annual_m': 710.5, 'daily': 1_947_000, 'city_pop': 3_800_000},
    'Tokyo (Tokyo)': {'annual_m': 433.3, 'daily': 1_187_000, 'city_pop': 37_400_000},
    'Nagoya (Nagoya)': {'annual_m': 422.9, 'daily': 1_158_000, 'city_pop': 9_200_000},
    'Shinagawa (Tokyo)': {'annual_m': 302.7, 'daily': 829_000, 'city_pop': 37_400_000},
}

# ============================================================
# OKAMI DATA
# ============================================================
okami_pop = 8_260_000  # Greater Okami Metropolitan Area

# Aggregate by station name
from collections import defaultdict
stations = defaultdict(lambda: {'or': 0, 'metro': 0, 'private': 0, 'total': 0})
for _, row in r.iterrows():
    name = str(row.get('name', '')).strip()
    if not name or name == 'None':
        continue
    system = str(row.get('system', '')).strip()
    daily = int(row.get('daily_ridership', 0))
    stations[name]['total'] += daily
    if system == 'OR':
        stations[name]['or'] += daily
    elif system == 'Metro':
        stations[name]['metro'] += daily
    elif system == 'Private':
        stations[name]['private'] += daily

sorted_stations = sorted(stations.items(), key=lambda x: x[1]['total'], reverse=True)

# Total system ridership
total_daily = sum(s['total'] for _, s in stations.items())
total_or = sum(s['or'] for _, s in stations.items())
total_metro = sum(s['metro'] for _, s in stations.items())
total_private = sum(s['private'] for _, s in stations.items())

# Count records vs unique stations
n_records = len(r)
n_unique = len(stations)

print("=" * 80)
print("RIDERSHIP COMPARISON: OKAMI vs REAL-WORLD STATIONS")
print("=" * 80)

print(f"\n{'Station':<25s} {'Annual M':>10s} {'Daily':>12s} {'Trips/capita':>14s}  {'City pop':>12s}")
print("-" * 80)

# Real world
for name, data in real_world.items():
    per_cap = data['daily'] / data['city_pop']
    print(f"  {name:<25s} {data['annual_m']:>9.1f}M {data['daily']:>11,} {per_cap:>13.4f}  {data['city_pop']:>11,}")

# Okami top 5
print(f"  {'--- OKAMI ---':<25s}")
for i, (name, s) in enumerate(sorted_stations[:5], 1):
    annual_m = s['total'] * 365 / 1e6
    per_cap = s['total'] / okami_pop
    print(f"  {name:<25s} {annual_m:>9.1f}M {s['total']:>11,} {per_cap:>13.4f}  {okami_pop:>11,}")

# ============================================================
# SYSTEM-LEVEL COMPARISON
# ============================================================
print(f"\n{'='*80}")
print("SYSTEM-LEVEL COMPARISON")
print("=" * 80)

# Real-world Tokyo totals (approximate, 2023)
tokyo_rail_daily = 40_000_000  # ~40M daily across all operators
tokyo_pop = 37_400_000

# Okami totals
print(f"\n  {'System':<25s} {'Daily':>12s} {'Annual M':>10s} {'% of total':>10s}")
print(f"  {'-'*60}")
print(f"  {'OR Harujima':<25s} {total_or:>12,} {total_or*365/1e6:>9.1f}M {total_or/total_daily*100:>9.1f}%")
print(f"  {'Okami Metro':<25s} {total_metro:>12,} {total_metro*365/1e6:>9.1f}M {total_metro/total_daily*100:>9.1f}%")
print(f"  {'Private railways':<25s} {total_private:>12,} {total_private*365/1e6:>9.1f}M {total_private/total_daily*100:>9.1f}%")
print(f"  {'TOTAL':<25s} {total_daily:>12,} {total_daily*365/1e6:>9.1f}M {100.0:>9.1f}%")

print(f"\n  Okami metro population: {okami_pop:,}")
print(f"  Total daily rail trips: {total_daily:,}")
print(f"  Trips per capita per day: {total_daily/okami_pop:.2f}")

print(f"\n  --- Real-world comparison ---")
print(f"  Tokyo metro population: {tokyo_pop:,}")
print(f"  Tokyo total daily rail trips: ~{tokyo_rail_daily:,}")
print(f"  Tokyo trips per capita per day: {tokyo_rail_daily/tokyo_pop:.2f}")

print(f"\n  Okami per-capita rail usage: {total_daily/okami_pop:.2f} trips/day")
print(f"  Tokyo per-capita rail usage: {tokyo_rail_daily/tokyo_pop:.2f} trips/day")
print(f"  Ratio (Okami/Tokyo): {total_daily/okami_pop / (tokyo_rail_daily/tokyo_pop):.1f}x")

# ============================================================
# STATION COUNT COMPARISON
# ============================================================
print(f"\n{'='*80}")
print("STATION COUNT COMPARISON")
print("=" * 80)

# Count stations by system
or_count = len(r[r['system'] == 'OR'])
metro_count = len(r[r['system'] == 'Metro'])
priv_count = len(r[r['system'] == 'Private'])

print(f"\n  Okami records: {n_records} (unique stations: {n_unique})")
print(f"  OR records: {or_count}")
print(f"  Metro records: {metro_count}")
print(f"  Private records: {priv_count}")

# ============================================================
# TOP 10 DETAILED
# ============================================================
print(f"\n{'='*80}")
print("TOP 10 OKAMI STATIONS — DETAILED BREAKDOWN")
print("=" * 80)

print(f"\n  {'#':>2s} {'Station':<25s} {'Daily':>10s} {'Annual M':>9s} {'OR':>10s} {'Metro':>10s} {'Private':>10s} {'% of total':>10s}")
print(f"  {'-'*90}")

for i, (name, s) in enumerate(sorted_stations[:10], 1):
    annual_m = s['total'] * 365 / 1e6
    pct = s['total'] / total_daily * 100
    print(f"  {i:>2d} {name:<25s} {s['total']:>10,} {annual_m:>8.1f}M {s['or']:>10,} {s['metro']:>10,} {s['private']:>10,} {pct:>9.1f}%")

# ============================================================
# ASSESSMENT
# ============================================================
print(f"\n{'='*80}")
print("ASSESSMENT")
print("=" * 80)

chuo_daily = sorted_stations[0][1]['total']
shinjuku_daily = real_world['Shinjuku (Tokyo)']['daily']
tokyo_station_daily = real_world['Tokyo (Tokyo)']['daily']

print(f"""
  1. OKAMI CHUO vs SHINJUKU:
     Okami Chuo: {chuo_daily:,} daily ({chuo_daily*365/1e6:.1f}M annual)
     Shinjuku:   {shinjuku_daily:,} daily ({real_world['Shinjuku (Tokyo)']['annual_m']:.1f}M annual)
     Ratio: {chuo_daily/shinjuku_daily*100:.1f}% of Shinjuku
     Okami pop is {okami_pop/tokyo_pop*100:.1f}% of Tokyo pop
     Per-capita: Okami Chuo serves {chuo_daily/okami_pop:.4f} trips/capita
                 Shinjuku serves    {shinjuku_daily/tokyo_pop:.4f} trips/capita
     → Okami Chuo is {chuo_daily/okami_pop / (shinjuku_daily/tokyo_pop):.1f}x more concentrated per capita

  2. OKAMI CHUO vs TOKYO STATION:
     Okami Chuo: {chuo_daily:,} daily
     Tokyo Sta:  {tokyo_station_daily:,} daily
     Ratio: {chuo_daily/tokyo_station_daily*100:.1f}% of Tokyo Station
     → Okami Chuo is LARGER than Tokyo Station, which is reasonable
       (Tokyo Station is the JR hub; Shinjuku is the multi-operator hub)
       (Okami Chuo is BOTH the JR hub AND the multi-operator hub)

  3. TOTAL SYSTEM RIDERSHIP:
     Okami: {total_daily:,} daily for {okami_pop:,} people = {total_daily/okami_pop:.2f} trips/capita
     Tokyo: ~{tokyo_rail_daily:,} daily for {tokyo_pop:,} people = {tokyo_rail_daily/tokyo_pop:.2f} trips/capita
     Ratio: {total_daily/okami_pop / (tokyo_rail_daily/tokyo_pop):.1f}x

     → Okami has {total_daily/okami_pop:.2f} rail trips per person per day
     → Tokyo has {tokyo_rail_daily/tokyo_pop:.2f} rail trips per person per day
     → This is {total_daily/okami_pop / (tokyo_rail_daily/tokyo_pop):.1f}x the Tokyo rate

  4. CONCENTRATION:
     Top 1 station (Chuo): {chuo_daily/total_daily*100:.1f}% of all rail trips
     Top 5 stations: {sum(s['total'] for _, s in sorted_stations[:5])/total_daily*100:.1f}% of all rail trips
     Top 10 stations: {sum(s['total'] for _, s in sorted_stations[:10])/total_daily*100:.1f}% of all rail trips

     In Tokyo, top 5 stations (Shinjuku, Shibuya, Ikebukuro, Umeda, Yokohama)
     carry roughly {sum(d['daily'] for d in real_world.values() if d['daily'] > 1_000_000)/tokyo_rail_daily*100:.1f}% of total rail trips
""")
