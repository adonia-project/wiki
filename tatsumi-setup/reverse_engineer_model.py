import geopandas as gpd, sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
ridership = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

# Reverse-engineer the formula
# daily_ridership = local_ridership + hub_bonus (probably)
# local_ridership = f(catchment_pop, d_center_km) (probably)

print("=== REVERSE ENGINEERING THE FORMULA ===")

# Check: daily_ridership = local_ridership + hub_bonus?
ridership['calc_total'] = ridership['local_ridership'] + ridership['hub_bonus']
ridership['diff'] = ridership['daily_ridership'] - ridership['calc_total']
print(f"daily = local + hub_bonus? max diff: {ridership['diff'].abs().max():.1f}")

# Check: local_ridership = f(catchment_pop, d_center_km)?
# Try: local = catchment_pop * capture_rate * distance_decay
# Let's compute the implied capture rate
ridership['implied_rate'] = ridership['local_ridership'] / ridership['catchment_pop']
print(f"\nImplied capture rate (local/catchment_pop):")
print(f"  min: {ridership['implied_rate'].min():.4f}")
print(f"  max: {ridership['implied_rate'].max():.4f}")
print(f"  mean: {ridership['implied_rate'].mean():.4f}")
print(f"  median: {ridership['implied_rate'].median():.4f}")

# Check if capture rate varies with distance from center
print(f"\nCapture rate vs distance from center:")
for d_range in [(0, 1), (1, 2), (2, 5), (5, 10), (10, 20), (20, 50)]:
    subset = ridership[(ridership['d_center_km'] >= d_range[0]) & (ridership['d_center_km'] < d_range[1])]
    if len(subset) > 0:
        print(f"  {d_range[0]}-{d_range[1]}km: {len(subset)} stations, rate={subset['implied_rate'].mean():.4f}, local={subset['local_ridership'].mean():,.0f}")

# Check hub_bonus values
print(f"\nHub bonus by n_lines:")
for n in sorted(ridership['n_lines'].unique()):
    subset = ridership[ridership['n_lines'] == n]
    print(f"  n_lines={n}: {len(subset)} stations, hub_bonus={subset['hub_bonus'].unique()}")

# Check: is n_lines the number of lines at that hub?
print(f"\nn_lines distribution: {ridership['n_lines'].value_counts().sort_index().to_dict()}")

# Check catchment_pop - is it the same for all stations at the same hub?
print(f"\nSample hub - Okami Chuo:")
chuo = ridership[ridership['name'] == 'Okami Chuo']
for _, r in chuo.iterrows():
    print(f"  {r['system']:>8}  catchment={r['catchment_pop']:>8.0f}  local={r['local_ridership']:>8.0f}  hub={r['hub_bonus']:>6.0f}  daily={r['daily_ridership']:>8.0f}  d={r['d_center_km']:.2f}")

# Check Otemachi
print(f"\nSample hub - Otemachi:")
ote = ridership[ridership['name'] == 'Otemachi']
for _, r in ote.iterrows():
    print(f"  {r['system']:>8}  catchment={r['catchment_pop']:>8.0f}  local={r['local_ridership']:>8.0f}  hub={r['hub_bonus']:>6.0f}  daily={r['daily_ridership']:>8.0f}  d={r['d_center_km']:.2f}")

# Check a non-hub station
print(f"\nSample non-hub - Koi:")
koi = ridership[ridership['name'] == 'Koi']
for _, r in koi.iterrows():
    print(f"  {r['system']:>8}  catchment={r['catchment_pop']:>8.0f}  local={r['local_ridership']:>8.0f}  hub={r['hub_bonus']:>6.0f}  daily={r['daily_ridership']:>8.0f}  d={r['d_center_km']:.2f}")
