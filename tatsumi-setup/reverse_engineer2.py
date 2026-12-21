import geopandas as gpd, sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
ridership = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

# Check the max diff issue
ridership['calc'] = ridership['local_ridership'] + ridership['hub_bonus']
ridership['diff'] = ridership['daily_ridership'] - ridership['calc']
diff_rows = ridership[ridership['diff'].abs() > 100]
print(f"Rows with diff > 100: {len(diff_rows)}")
if len(diff_rows) > 0:
    for _, r in diff_rows.head(10).iterrows():
        print(f"  {r['name']:>30s} {r['system']:>8s} local={r['local_ridership']:>8.0f} hub={r['hub_bonus']:>6.0f} daily={r['daily_ridership']:>8.0f} calc={r['calc']:>8.0f} diff={r['diff']:>8.0f}")

# Check capture rate by system
print(f"\n=== CAPTURE RATE BY SYSTEM ===")
for sys_name in sorted(ridership['system'].unique()):
    subset = ridership[ridership['system'] == sys_name]
    rate = subset['local_ridership'] / subset['catchment_pop']
    print(f"  {sys_name}: min={rate.min():.4f} max={rate.max():.4f} mean={rate.mean():.4f} median={rate.median():.4f}")

# Check capture rate by system AND distance
print(f"\n=== CAPTURE RATE BY SYSTEM AND DISTANCE ===")
for sys_name in sorted(ridership['system'].unique()):
    print(f"\n  {sys_name}:")
    for d_range in [(0, 1), (1, 2), (2, 5), (5, 10), (10, 20), (20, 50)]:
        subset = ridership[(ridership['system'] == sys_name) & 
                          (ridership['d_center_km'] >= d_range[0]) & 
                          (ridership['d_center_km'] < d_range[1])]
        if len(subset) > 0:
            rate = subset['local_ridership'] / subset['catchment_pop']
            print(f"    {d_range[0]:>2}-{d_range[1]:>2}km: {len(subset):>3} stations, rate={rate.mean():.4f} (min={rate.min():.4f}, max={rate.max():.4f})")

# Check if catchment_pop is per-system or shared
print(f"\n=== CATCHMENT POP AT SHARED HUBS ===")
shared = ['Okami Chuo', 'Otemachi', 'Hozumi-Oiwake', 'Tobe Kaigan', 'Tedori Chuo']
for name in shared:
    rows = ridership[ridership['name'] == name]
    if len(rows) > 0:
        pops = rows['catchment_pop'].unique()
        print(f"  {name}: catchment_pops={pops}, n_rows={len(rows)}")
        for _, r in rows.iterrows():
            rate = r['local_ridership'] / r['catchment_pop'] if r['catchment_pop'] > 0 else 0
            print(f"    {r['system']:>8s}  catchment={r['catchment_pop']:>8.0f}  local={r['local_ridership']:>8.0f}  rate={rate:.4f}  n_lines={r['n_lines']}")
