import sys
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

# Load prefecture data
prefs = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Okaiken Prefectures 20260608.shp')

# Load ridership
riders = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

# ============================================================
# PREFECTURE POPULATIONS
# ============================================================
print("=" * 80)
print("PREFECTURE POPULATIONS (from municipal data)")
print("=" * 80)

# Harujima island prefectures (Okaiken__2 == 'Harujima')
harujima = prefs[prefs['Okaiken__2'] == 'Harujima']
print(f"\n  Harujima island prefectures:")
for _, p in harujima.sort_values('POPULATION', ascending=False).iterrows():
    print(f"    {p['Prefecture']:<25s} {int(p['POPULATION']):>10,}  {p['Okaiken_Pr']}  {p['Okaiken__3']}")

harujima_pop = int(harujima['POPULATION'].sum())
print(f"  {'Harujima total':<25s} {harujima_pop:>10,}")

# Okami-region prefectures (Okaiken_Pr == 'Okami')
okami_region = prefs[prefs['Okaiken_Pr'] == 'Okami']
print(f"\n  Okami-region prefectures (Okaiken_Pr == 'Okami'):")
for _, p in okami_region.sort_values('POPULATION', ascending=False).iterrows():
    print(f"    {p['Prefecture']:<25s} {int(p['POPULATION']):>10,}  {p['Okaiken__3']}")

okami_region_pop = int(okami_region['POPULATION'].sum())
print(f"  {'Okami region total':<25s} {okami_region_pop:>10,}")

# ============================================================
# RIDERSHIP BY PREFECTURE (from station data)
# ============================================================
print(f"\n{'='*80}")
print("RIDERSHIP BY PREFECTURE (from station data)")
print("=" * 80)

pref_ridership = {}
for _, row in riders.iterrows():
    pref = str(row.get('prefecture', '')).strip()
    if not pref or pref == 'None':
        continue
    daily = int(row.get('daily_ridership', 0))
    if pref not in pref_ridership:
        pref_ridership[pref] = 0
    pref_ridership[pref] += daily

# Map prefecture names between ridership and municipal data
# Ridership uses: 'Okami Metropolis', 'Yamagata Prefecture', etc.
# Municipal uses: 'Okami Metropolis', 'Yamagata Prefecture', etc.
print(f"\n  {'Prefecture':<25s} {'Population':>12s} {'Daily rail':>12s} {'Trips/cap':>10s}")
print(f"  {'-'*65}")

# Match prefectures
total_pop = 0
total_daily = 0

for _, p in okami_region.sort_values('POPULATION', ascending=False).iterrows():
    pref_name = p['Prefecture']
    if pref_name == 'Okami Metropolis':
        pref_name_r = 'Okami Metropolis'
    else:
        pref_name_r = pref_name + ' Prefecture'
    
    pop = int(p['POPULATION'])
    daily = pref_ridership.get(pref_name_r, pref_ridership.get(pref_name, 0))
    per_cap = daily / pop if pop > 0 else 0
    
    print(f"  {pref_name:<25s} {pop:>12,} {daily:>12,} {per_cap:>9.2f}")
    total_pop += pop
    total_daily += daily

print(f"  {'-'*65}")
print(f"  {'OKAMI REGION TOTAL':<25s} {total_pop:>12,} {total_daily:>12,} {total_daily/total_pop:>9.2f}")

# ============================================================
# COMPARISON
# ============================================================
print(f"\n{'='*80}")
print("COMPARISON TO REAL-WORLD METROPOLITAN AREAS")
print("=" * 80)

tokyo_pop = 37_400_000
tokyo_daily = 40_000_000
osaka_pop = 19_000_000
osaka_daily = 10_000_000

print(f"\n  {'Region':<40s} {'Pop':>12s} {'Daily rail':>12s} {'Trips/cap':>10s}")
print(f"  {'-'*80}")
print(f"  {'Tokyo Metro Area (real)':<40s} {tokyo_pop:>12,} {tokyo_daily:>12,} {tokyo_daily/tokyo_pop:>9.2f}")
print(f"  {'Osaka Metro Area (real)':<40s} {osaka_pop:>12,} {osaka_daily:>12,} {osaka_daily/osaka_pop:>9.2f}")
print(f"  {'Okami Metropolis (municipal)':<40s} {int(prefs[prefs['Prefecture']=='Okami Metropolis'].iloc[0]['POPULATION']):>12,} {pref_ridership.get('Okami Metropolis',0):>12,} {pref_ridership.get('Okami Metropolis',0)/int(prefs[prefs['Prefecture']=='Okami Metropolis'].iloc[0]['POPULATION']):>9.2f}")
print(f"  {'Okami region (7 prefs, municipal)':<40s} {total_pop:>12,} {total_daily:>12,} {total_daily/total_pop:>9.2f}")
print(f"  {'Harujima island (all prefs)':<40s} {harujima_pop:>12,}")

# ============================================================
# STATION LEVEL
# ============================================================
print(f"\n{'='*80}")
print("STATION-LEVEL CHECK")
print("=" * 80)

chuo_daily = int(riders[riders['name'] == 'Okami Chuo']['daily_ridership'].sum())
print(f"\n  Okami Chuo: {chuo_daily:,} daily")
print(f"    vs Okami Metropolis pop ({int(prefs[prefs['Prefecture']=='Okami Metropolis'].iloc[0]['POPULATION']):,}): {chuo_daily/int(prefs[prefs['Prefecture']=='Okami Metropolis'].iloc[0]['POPULATION']):.4f} trips/capita")
print(f"    vs Okami region pop ({total_pop:,}): {chuo_daily/total_pop:.4f} trips/capita")
print(f"  Shinjuku:   3,190,000 daily")
print(f"    vs Tokyo metro pop (37,400,000): {3190000/37400000:.4f} trips/capita")
print(f"  Ratio (Chuo/region vs Shinjuku/Tokyo): {chuo_daily/total_pop / (3190000/37400000):.1f}x")
