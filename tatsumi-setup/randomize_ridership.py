import geopandas as gpd, numpy as np, sys, os
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP_v3.gpkg'
gdf = gpd.read_file(path, layer='OKAMI_STATION_RIDERSHIP')

print(f"Original rows: {len(gdf)}")
print(f"Unique daily_ridership values: {gdf['daily_ridership'].nunique()}")

np.random.seed(42)

# Add variation while preserving approximate totals
# Use a lognormal-ish noise that keeps values realistic
for idx, row in gdf.iterrows():
    daily = row['daily_ridership']
    local = row['local_ridership']
    hub = row['hub_bonus']
    catchment = row['catchment_pop']
    
    # Noise factor: ±10% with normal distribution
    noise = np.random.normal(1.0, 0.08)
    noise = max(0.85, min(1.15, noise))  # clamp
    
    # For Metro, daily is independent of local+hub, so just add noise to daily
    # For OR/Private/Shinkansen, daily = local + hub
    if row['system'] == 'Metro':
        new_daily = int(round(daily * noise, 0))
        new_local = int(round(local * noise, 0))
        new_hub = int(round(hub * np.random.normal(1.0, 0.05), 0))
    else:
        new_local = int(round(local * noise, 0))
        new_hub = int(round(hub * np.random.normal(1.0, 0.05), 0))
        new_daily = new_local + new_hub
    
    # Catchment pop adjusted proportionally
    if catchment > 0:
        new_catchment = int(round(catchment * noise, 0))
    else:
        new_catchment = catchment
    
    gdf.at[idx, 'daily_ridership'] = new_daily
    gdf.at[idx, 'local_ridership'] = new_local
    gdf.at[idx, 'hub_bonus'] = new_hub
    gdf.at[idx, 'catchment_pop'] = new_catchment

# Ensure no exact duplicates in daily_ridership within each system
for sys in gdf['system'].unique():
    subset = gdf[gdf['system'] == sys]
    dups = subset[subset.duplicated('daily_ridership', keep=False)]
    for idx in dups.index:
        # Add a small unique offset
        offset = np.random.randint(1, 50)
        gdf.at[idx, 'daily_ridership'] += offset

print(f"After randomization: unique daily_ridership values: {gdf['daily_ridership'].nunique()}")

# Report totals
print("\n=== Updated totals ===")
for sys in sorted(gdf['system'].unique()):
    subset = gdf[gdf['system'] == sys]
    print(f"  {sys}: {len(subset)} stations, daily = {subset['daily_ridership'].sum():,.0f}")

# Show sample
print("\n=== Sample OR stations ===")
or_s = gdf[gdf['system'] == 'OR'].head(15)
print(or_s[['name', 'daily_ridership', 'local_ridership', 'hub_bonus', 'catchment_pop']].to_string())

# Save as v4
output_path = path.replace('_v3.gpkg', '_v4.gpkg')
if os.path.exists(output_path):
    os.remove(output_path)
gdf.to_file(output_path, driver='GPKG', layer='OKAMI_STATION_RIDERSHIP')
print(f"\nSaved to {output_path}")

print("Done.")
