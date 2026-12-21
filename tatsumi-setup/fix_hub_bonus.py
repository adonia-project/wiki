import geopandas as gpd, numpy as np, sys, os
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP_v3.gpkg'
gdf = gpd.read_file(path, layer='OKAMI_STATION_RIDERSHIP')

# Find stations that appear in multiple systems
multi = gdf.groupby('name').filter(lambda x: len(x) > 1)
print("=== Stations appearing in multiple systems ===")
for name in sorted(multi['name'].unique()):
    rows = gdf[gdf['name'] == name]
    systems = rows['system'].tolist()
    total = rows['daily_ridership'].sum()
    print(f"  {name:<25s}  systems={systems}  total_daily={total:>12,.0f}  n_lines={rows['n_lines'].max()}")

# New hub bonus tiers
def calc_hub_bonus(n_lines):
    if n_lines <= 1: return 0
    elif n_lines == 2: return 15000
    elif n_lines == 3: return 35000
    elif n_lines == 4: return 60000
    elif n_lines == 5: return 90000
    elif n_lines == 6: return 120000
    elif n_lines == 7: return 160000
    else: return 200000

# Cross-system transfer bonus: if a station appears in 2+ systems, add bonus
system_counts = gdf.groupby('name')['system'].nunique()
def transfer_bonus(name):
    n_systems = system_counts.get(name, 1)
    if n_systems >= 3: return 50000
    elif n_systems == 2: return 25000
    return 0

np.random.seed(42)

# Recalculate
for idx, row in gdf.iterrows():
    name = row['name']
    old_daily = row['daily_ridership']
    local = row['local_ridership']
    n_lines = row['n_lines']
    system = row['system']
    
    # New hub bonus
    new_hub = calc_hub_bonus(n_lines)
    
    # Transfer bonus
    t_bonus = transfer_bonus(name)
    
    # Noise
    noise = np.random.normal(1.0, 0.08)
    noise = max(0.85, min(1.15, noise))
    
    new_local = int(round(local * noise, 0))
    
    if system == 'Metro':
        # Metro daily is independent; scale old daily and add transfer bonus
        new_daily = int(round(old_daily * noise, 0)) + new_hub + t_bonus - calc_hub_bonus(int(n_lines))
        # Actually simpler: keep old daily ratio but boost with new hub
        # Just use: old_daily * noise + extra_hub + transfer
        old_hub = calc_hub_bonus(int(n_lines)) if system != 'Metro' else 0
        new_daily = int(round(old_daily * noise, 0)) + (new_hub - old_hub) + t_bonus
    else:
        new_daily = new_local + new_hub + t_bonus
    
    new_catchment = int(round(row['catchment_pop'] * noise, 0)) if row['catchment_pop'] > 0 else row['catchment_pop']
    
    gdf.at[idx, 'daily_ridership'] = new_daily
    gdf.at[idx, 'local_ridership'] = new_local
    gdf.at[idx, 'hub_bonus'] = new_hub + t_bonus
    gdf.at[idx, 'catchment_pop'] = new_catchment

# Deduplicate
for sys in gdf['system'].unique():
    subset = gdf[gdf['system'] == sys]
    dups = subset[subset.duplicated('daily_ridership', keep=False)]
    for idx in dups.index:
        gdf.at[idx, 'daily_ridership'] += np.random.randint(1, 50)

# Report top 20
print("\n=== Top 20 busiest stations ===")
top = gdf.nlargest(20, 'daily_ridership')
for _, r in top.iterrows():
    print(f"  {r['name']:<25s}  {r['system']:<10s}  lines={int(r['n_lines'])}  daily={r['daily_ridership']:>12,.0f}  ({r['area_name']})")

# Totals
print("\n=== Totals ===")
for sys in sorted(gdf['system'].unique()):
    subset = gdf[gdf['system'] == sys]
    print(f"  {sys}: {len(subset)} stations, daily = {subset['daily_ridership'].sum():,.0f}")

# Save
output_path = path.replace('_v3.gpkg', '_v4.gpkg')
if os.path.exists(output_path):
    os.remove(output_path)
gdf.to_file(output_path, driver='GPKG', layer='OKAMI_STATION_RIDERSHIP')
print(f"\nSaved to {output_path}")
