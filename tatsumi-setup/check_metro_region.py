import sys
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

base = r'C:\Users\Carl\OneDrive\Pictures\02 CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
r = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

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
    daily = sub['daily_ridership'].sum()
    n_stations = len(sub)
    systems = sub['system'].value_counts().to_dict()
    pref_stats[pref] = {
        'daily': daily,
        'stations': n_stations,
        'systems': systems,
    }

# Sort by daily ridership
for pref, data in sorted(pref_stats.items(), key=lambda x: x[1]['daily'], reverse=True):
    print(f"\n  {pref}")
    print(f"    Daily ridership: {data['daily']:>12,}")
    print(f"    Stations: {data['stations']}")
    print(f"    Systems: {data['systems']}")

# ============================================================
# TOTAL
# ============================================================
total_daily = r['daily_ridership'].sum()
print(f"\n{'='*80}")
print(f"TOTAL DAILY RIDERSHIP (all prefectures): {total_daily:,}")
print(f"=" * 80)

# ============================================================
# OKAMI METROPOLITAN REGION
# ============================================================
# The metro region includes Okami Metropolis + surrounding prefectures
# that are served by the Okami rail network (OR, Metro, Private)
# Let's see which prefectures are "Greater Okami" vs intercity

print(f"\n{'='*80}")
print("METROPOLITAN REGION ANALYSIS")
print("=" * 80)

# Okami Metropolis is the core
okami_daily = pref_stats.get('Okami Metropolis', {}).get('daily', 0)
okami_stations = pref_stats.get('Okami Metropolis', {}).get('stations', 0)
print(f"\n  Okami Metropolis (core city): {okami_daily:,} daily, {okami_stations} stations")

# Surrounding prefectures — these form the commuter belt
# In real Tokyo: Tokyo + Kanagawa + Saitama + Chiba + southern Ibaraki
# Let's see what prefectures surround Okami
print(f"\n  All prefectures served by Okami rail network:")
for pref, data in sorted(pref_stats.items(), key=lambda x: x[1]['daily'], reverse=True):
    pct = data['daily'] / total_daily * 100
    print(f"    {pref:<25s} {data['daily']:>12,} daily  {data['stations']:>4d} stations  {pct:>5.1f}%")

# ============================================================
# CATCHMENT POPULATION
# ============================================================
# The ridership model uses catchment_pop per station
# Let's sum the unique catchment populations
print(f"\n{'='*80}")
print("CATCHMENT POPULATION")
print("=" * 80)

# Sum catchment_pop by prefecture (unique stations only)
for pref in sorted(pref_stats.keys()):
    sub = r[r['prefecture'] == pref]
    # Sum unique catchment_pop (each station has its own catchment)
    total_catchment = sub['catchment_pop'].sum()
    print(f"  {pref:<25s} catchment_pop: {total_catchment:>10,}")

# ============================================================
# METROPOLITAN REGION DEFINITION
# ============================================================
# Define the metropolitan region as Okami Metropolis + prefectures
# where the rail network primarily serves Okami commuters
# (i.e., OR branch lines, private railways radiating from Okami)

# In the data, the key question is: which prefectures are part of
# the Okami commuter belt vs. separate intercity destinations?

# Let's check which prefectures have OR, Metro, AND Private service
print(f"\n{'='*80}")
print("PREFECTURES BY SYSTEM PRESENCE")
print("=" * 80)

for pref in sorted(pref_stats.keys()):
    sub = r[r['prefecture'] == pref]
    has_or = len(sub[sub['system'] == 'OR']) > 0
    has_metro = len(sub[sub['system'] == 'Metro']) > 0
    has_priv = len(sub[sub['system'] == 'Private']) > 0
    systems = []
    if has_or: systems.append('OR')
    if has_metro: systems.append('Metro')
    if has_priv: systems.append('Private')
    print(f"  {pref:<25s} {' + '.join(systems):<20s} {pref_stats[pref]['daily']:>12,} daily")
