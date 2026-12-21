import geopandas as gpd, numpy as np, sys, os
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP_v3.gpkg'
gdf = gpd.read_file(path, layer='OKAMI_STATION_RIDERSHIP')

# Calculate TOTAL lines at each station
# n_lines is the same for all records of the same system at the same station
# So take max n_lines per system, then sum across systems
station_system_lines = gdf.groupby(['name', 'system'])['n_lines'].max().reset_index()
station_total_lines = station_system_lines.groupby('name')['n_lines'].sum().to_dict()
station_n_systems = gdf.groupby('name')['system'].nunique().to_dict()

print("=== Stations with 5+ total lines ===")
big_hubs = [(name, lines) for name, lines in station_total_lines.items() if lines >= 5]
big_hubs.sort(key=lambda x: -x[1])
for name, lines in big_hubs[:20]:
    n_sys = station_n_systems[name]
    print(f"  {name:<25s}  total_lines={lines}  systems={n_sys}")

# New hub bonus based on TOTAL lines at station
def calc_hub_bonus(total_lines):
    if total_lines <= 1: return 0
    elif total_lines == 2: return 15000
    elif total_lines == 3: return 35000
    elif total_lines == 4: return 60000
    elif total_lines == 5: return 90000
    elif total_lines == 6: return 120000
    elif total_lines == 7: return 160000
    else: return 200000

# Transfer bonus
def transfer_bonus(n_systems):
    if n_systems >= 4: return 40000
    elif n_systems == 3: return 25000
    elif n_systems == 2: return 12000
    return 0

np.random.seed(42)

for idx, row in gdf.iterrows():
    name = row['name']
    old_daily = row['daily_ridership']
    local = row['local_ridership']
    system = row['system']
    
    total_lines = station_total_lines.get(name, int(row['n_lines']))
    n_sys = station_n_systems.get(name, 1)
    
    noise = np.random.normal(1.0, 0.08)
    noise = max(0.85, min(1.15, noise))
    t_bonus = transfer_bonus(n_sys)
    hub = calc_hub_bonus(total_lines)
    
    if system == 'Metro':
        # Scale old daily, but adjust for new hub vs old hub
        old_hub = calc_hub_bonus(int(row['n_lines']))  # what old hub would have been
        new_daily = int(round(old_daily * noise, 0)) + (hub - old_hub) + t_bonus
        new_local = int(round(local * noise, 0))
        new_hub = hub + t_bonus
    elif system == 'Shinkansen':
        new_daily = int(round(old_daily * noise, 0))
        new_local = new_daily
        new_hub = 0
    else:
        new_local = int(round(local * noise, 0))
        new_daily = new_local + hub + t_bonus
        new_hub = hub + t_bonus
    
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
print("\n=== Totals ===")
for sys in sorted(gdf['system'].unique()):
    subset = gdf[gdf['system'] == sys]
    print(f"  {sys}: {len(subset)} stations, daily = {subset['daily_ridership'].sum():,.0f}")

print("\n=== Top 20 busiest (combined across systems) ===")
combined = gdf.groupby('name').agg(
    total_daily=('daily_ridership', 'sum'),
    n_systems=('system', 'nunique'),
    total_lines=('n_lines', 'sum'),
    area=('area_name', 'first')
).reset_index()
top = combined.nlargest(20, 'total_daily')
for _, r in top.iterrows():
    print(f"  {r['name']:<25s}  sys={int(r['n_systems'])}  lines={int(r['total_lines'])}  daily={r['total_daily']:>12,.0f}  ({r['area']})")

# Save as v6
output_path = path.replace('_v3.gpkg', '_v7.gpkg')
gdf.to_file(output_path, driver='GPKG', layer='OKAMI_STATION_RIDERSHIP')
print(f"\nSaved to {output_path}")
