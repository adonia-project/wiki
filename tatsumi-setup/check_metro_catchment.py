import geopandas as gpd
import sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load ridership results
ridership = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

# Load Metro stations with line codes
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

# Load wards for catchment verification
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')

print("=" * 80)
print("BUSIEST STATION PER METRO LINE")
print("=" * 80)

# Metro line codes from memory
line_names = {
    'A': 'Asahi', 'B': 'Nanboku', 'C': 'Chuo', 'D': 'Tedorigawa',
    'G': 'Tokushige', 'H': 'Hitotsubashi', 'I': 'Imaichi',
    'K': 'Tokuyama', 'M': 'Miyoshi', 'N': 'Nagata',
    'P': 'Port Town', 'S': 'Shitayanagi', 'T': 'Tozai'
}

# Get line code from metro stations by matching geometry
metro_riders = ridership[ridership['system'] == 'Metro'].copy()

# Match Metro ridership to line codes by geometry
# Build a coord->line_code map from metro stations
coord_to_lines = defaultdict(list)
for _, row in metro.iterrows():
    key = (round(row.geometry.x, 4), round(row.geometry.y, 4))
    coord_to_lines[key].append(str(row.get('line_code', '')))

# Assign line codes to ridership
line_assignments = []
for _, row in metro_riders.iterrows():
    key = (round(row.geometry.x, 4), round(row.geometry.y, 4))
    lines = coord_to_lines.get(key, ['?'])
    line_assignments.append(lines[0] if lines else '?')

metro_riders['line_code'] = line_assignments

# For each line, show top 5 busiest and bottom 5
print(f"\n{'LINE':<8s} {'STATION':<30s} {'DAILY':>9s} {'LOCAL':>7s} {'HUB':>7s} {'CATCH':>8s} {'AREA':<15s} {'DIST':>5s}")
print("-" * 100)

for lc in sorted(metro_riders['line_code'].unique()):
    ln = line_names.get(lc, f'Line {lc}')
    line_data = metro_riders[metro_riders['line_code'] == lc].sort_values('daily_ridership', ascending=False)
    
    print(f"\n  Line {lc} ({ln}) — {len(line_data)} stations, total {line_data['daily_ridership'].sum():,}")
    print(f"  {'STATION':<30s} {'DAILY':>9s} {'LOCAL':>7s} {'HUB':>7s} {'CATCH':>8s} {'AREA':<15s} {'DIST':>5s}")
    print(f"  " + "-" * 90)
    
    for _, s in line_data.head(5).iterrows():
        print(f"  {s['name']:<30s} {s['daily_ridership']:>9,} {s['local_ridership']:>7,} {s['hub_bonus']:>7,} {s['catchment_pop']:>8,} {s['area_name']:<15s} {s['d_center_km']:>5.1f}km")
    if len(line_data) > 10:
        print(f"  ...")
        for _, s in line_data.tail(3).iterrows():
            print(f"  {s['name']:<30s} {s['daily_ridership']:>9,} {s['local_ridership']:>7,} {s['hub_bonus']:>7,} {s['catchment_pop']:>8,} {s['area_name']:<15s} {s['d_center_km']:>5.1f}km")

# ============================================================
# CHECK CATCHMENT CALCULATION
# ============================================================
print("\n" + "=" * 80)
print("METRO CATCHMENT VERIFICATION")
print("=" * 80)

# Check: for each Metro station, verify the catchment_pop makes sense
# Catchment = density * pi * r^2 where r = 0.8 km for Metro
# Check a few specific stations

CATCHMENT_RADIUS = 0.8  # km
catchment_area = math.pi * CATCHMENT_RADIUS * CATCHMENT_RADIUS  # ~2.01 km²

print(f"\nMetro catchment radius: {CATCHMENT_RADIUS} km")
print(f"Catchment area: {catchment_area:.2f} km²")
print(f"\nExpected: catchment_pop = density * {catchment_area:.2f}")
print(f"Expected: local_ridership = catchment_pop * 0.40 (Metro usage rate)")
print()

# Get ward densities
ward_densities = {}
for _, w in wards.iterrows():
    ward_densities[str(w.get('ward', '')).strip()] = {
        'density': float(w.get('density_per_km2', 0) or 0),
        'pop': int(w.get('population', 0) or 0),
        'area_km2': w.geometry.area * 111 * 111,  # rough area in km²
    }

print(f"{'WARD':<15s} {'POP':>10s} {'DENSITY':>10s} {'EST_AREA':>10s}")
print("-" * 50)
for wname, wd in sorted(ward_densities.items(), key=lambda x: -x[1]['density']):
    print(f"  {wname:<15s} {wd['pop']:>10,} {wd['density']:>10,.0f} {wd['area_km2']:>10.1f}")

# Check specific stations
print(f"\n{'STATION':<30s} {'WARD':<15s} {'DENSITY':>10s} {'EXP_CATCH':>10s} {'ACT_CATCH':>10s} {'EXP_LOCAL':>10s} {'ACT_LOCAL':>10s} {'MATCH':>5s}")
print("-" * 110)

# Pick stations from different wards
test_stations = []
for _, s in metro_riders.sort_values('daily_ridership', ascending=False).head(20).iterrows():
    test_stations.append(s)

# Also get some from less busy stations
for _, s in metro_riders.sort_values('daily_ridership').head(10).iterrows():
    test_stations.append(s)

# Get density for each test station
for s in test_stations:
    pt = s.geometry
    ward_name = ''
    ward_density = 0
    for _, w in wards.iterrows():
        if w.geometry.contains(pt):
            ward_name = str(w.get('ward', '')).strip()
            ward_density = float(w.get('density_per_km2', 0) or 0)
            break
    
    if ward_density > 0:
        expected_catch = ward_density * catchment_area
        expected_local = expected_catch * 0.40
        actual_catch = s['catchment_pop']
        actual_local = s['local_ridership']
        match = 'OK' if abs(expected_catch - actual_catch) / max(expected_catch, 1) < 0.2 else 'CHECK'
        
        print(f"  {s['name']:<30s} {ward_name:<15s} {ward_density:>10,.0f} {expected_catch:>10,.0f} {actual_catch:>10,.0f} {expected_local:>10,.0f} {actual_local:>10,.0f} {match:>5s}")
    else:
        print(f"  {s['name']:<30s} {'(no ward)':<15s} {'N/A':>10s} {'N/A':>10s} {s['catchment_pop']:>10,.0f} {'N/A':>10s} {s['local_ridership']:>10,.0f} {'???':>5s}")

# ============================================================
# CHECK: Are catchment values reasonable?
# ============================================================
print(f"\n{'=' * 80}")
print("CATCHMENT SUMMARY STATISTICS")
print("=" * 80)

metro_catch = metro_riders['catchment_pop']
print(f"\nMetro catchment_pop:")
print(f"  Min:    {metro_catch.min():>10,.0f}")
print(f"  Max:    {metro_catch.max():>10,.0f}")
print(f"  Mean:   {metro_catch.mean():>10,.0f}")
print(f"  Median: {metro_catch.median():>10,.0f}")
print(f"  Stdev:  {metro_catch.std():>10,.0f}")

# Check if any stations have 0 or very low catchment
zero_catch = metro_riders[metro_riders['catchment_pop'] < 1000]
print(f"\nMetro stations with catchment < 1000: {len(zero_catch)}")
for _, s in zero_catch.iterrows():
    print(f"  {s['name']:<30s} catch={s['catchment_pop']:>8,.0f}  area={s['area_name']:<15s}  pref={s['prefecture']}")

# Check if any stations have unrealistic high catchment
high_catch = metro_riders[metro_riders['catchment_pop'] > 200000]
print(f"\nMetro stations with catchment > 200K: {len(high_catch)}")
for _, s in high_catch.iterrows():
    print(f"  {s['name']:<30s} catch={s['catchment_pop']:>8,.0f}  area={s['area_name']:<15s}  daily={s['daily_ridership']:,}")
