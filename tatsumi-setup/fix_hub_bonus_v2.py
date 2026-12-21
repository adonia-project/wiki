import geopandas as gpd, numpy as np, sys, os
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP_v3.gpkg'
gdf = gpd.read_file(path, layer='OKAMI_STATION_RIDERSHIP')

# Original totals for calibration
orig_totals = {}
for sys in gdf['system'].unique():
    orig_totals[sys] = gdf[gdf['system'] == sys]['daily_ridership'].sum()
print("Original totals:")
for sys, tot in orig_totals.items():
    print(f"  {sys}: {tot:,.0f}")

# New hub bonus tiers (only for OR/Private, not Metro which has its own)
def calc_hub_bonus(n_lines):
    if n_lines <= 1: return 0
    elif n_lines == 2: return 15000
    elif n_lines == 3: return 35000
    elif n_lines == 4: return 60000
    elif n_lines == 5: return 90000
    elif n_lines == 6: return 120000
    elif n_lines == 7: return 160000
    else: return 200000

# Cross-system transfer bonus
system_counts = gdf.groupby('name')['system'].nunique()
def transfer_bonus(name):
    n = system_counts.get(name, 1)
    if n >= 4: return 40000
    elif n == 3: return 25000
    elif n == 2: return 12000
    return 0

np.random.seed(42)

# Recalculate
for idx, row in gdf.iterrows():
    name = row['name']
    old_daily = row['daily_ridership']
    local = row['local_ridership']
    n_lines = int(row['n_lines'])
    system = row['system']
    
    noise = np.random.normal(1.0, 0.08)
    noise = max(0.85, min(1.15, noise))
    t_bonus = transfer_bonus(name)
    
    if system == 'Metro':
        # Metro: keep old daily (already calibrated), just add noise + transfer
        new_daily = int(round(old_daily * noise, 0)) + t_bonus
        new_local = int(round(local * noise, 0))
        new_hub = t_bonus  # transfer only for Metro
    elif system == 'Shinkansen':
        # Shinkansen: use provided values, just add noise
        new_daily = int(round(old_daily * noise, 0))
        new_local = new_daily
        new_hub = 0
    else:
        # OR/Private: daily = local + hub + transfer
        new_hub = calc_hub_bonus(n_lines)
        new_local = int(round(local * noise, 0))
        new_daily = new_local + new_hub + t_bonus
        new_hub = new_hub + t_bonus
    
    new_catchment = int(round(row['catchment_pop'] * noise, 0)) if row['catchment_pop'] > 0 else row['catchment_pop']
    
    gdf.at[idx, 'daily_ridership'] = new_daily
    gdf.at[idx, 'local_ridership'] = new_local
    gdf.at[idx, 'hub_bonus'] = new_hub
    gdf.at[idx, 'catchment_pop'] = new_catchment

# Deduplicate
for sys in gdf['system'].unique():
    subset = gdf[gdf['system'] == sys]
    dups = subset[subset.duplicated('daily_ridership', keep=False)]
    for idx in dups.index:
        gdf.at[idx, 'daily_ridership'] += np.random.randint(1, 50)

# Report
print("\n=== New totals ===")
for sys in sorted(gdf['system'].unique()):
    subset = gdf[gdf['system'] == sys]
    print(f"  {sys}: {len(subset)} stations, daily = {subset['daily_ridership'].sum():,.0f}")

print("\n=== Top 20 busiest individual station records ===")
top = gdf.nlargest(20, 'daily_ridership')
for _, r in top.iterrows():
    print(f"  {r['name']:<25s}  {r['system']:<10s}  lines={int(r['n_lines'])}  daily={r['daily_ridership']:>12,.0f}  ({r['area_name']})")

# Combined station totals (across systems)
print("\n=== Top 15 busiest stations (combined across systems) ===")
combined = gdf.groupby('name').agg(
    total_daily=('daily_ridership', 'sum'),
    n_systems=('system', 'nunique'),
    max_lines=('n_lines', 'max'),
    area=('area_name', 'first')
).reset_index()
top_combined = combined.nlargest(15, 'total_daily')
for _, r in top_combined.iterrows():
    print(f"  {r['name']:<25s}  systems={int(r['n_systems'])}  lines={int(r['max_lines'])}  combined_daily={r['total_daily']:>12,.0f}  ({r['area']})")

# Save as v5
output_path = path.replace('_v3.gpkg', '_v5.gpkg')
gdf.to_file(output_path, driver='GPKG', layer='OKAMI_STATION_RIDERSHIP')
print(f"\nSaved to {output_path}")
