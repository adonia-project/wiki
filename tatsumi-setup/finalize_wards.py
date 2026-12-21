import geopandas as gpd
import json, sys
from shapely.ops import unary_union
sys.stdout.reconfigure(encoding='utf-8')

ward_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'
station_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'

# Load data
wards = gpd.read_file(ward_path)
muni = gpd.read_file(muni_gpkg)
stations = gpd.read_file(station_gpkg)

okami = muni[muni['Name'] == 'Okami'].geometry.iloc[0]
okami_pop = 12504812  # from municipal data

print(f"Loaded {len(wards)} wards, {len(stations)} stations")
print(f"Okami population: {okami_pop:,}")

# 1. Trim ward borders to Okami municipal boundary
print("\n--- Trimming to municipal boundary ---")
trimmed = []
for _, row in wards.iterrows():
    clipped = row.geometry.intersection(okami)
    if not clipped.is_empty and clipped.area > 0.000001:
        trimmed.append({
            'ward': row['ward'],
            'geometry': clipped
        })

ward_gdf = gpd.GeoDataFrame(trimmed, crs='EPSG:4326')
print(f"Trimmed: {len(ward_gdf)} wards")

# 2. Recalculate areas in km²
# Use a projected CRS for accurate area calculation
ward_proj = ward_gdf.to_crs('EPSG:3857')  # Web Mercator
ward_gdf['area_km2'] = round(ward_proj.geometry.area / 1e6, 1)

print("\n--- Areas ---")
for _, row in ward_gdf.iterrows():
    print(f"  {row['ward']}: {row['area_km2']} km²")

total_area = ward_gdf['area_km2'].sum()
print(f"  Total: {total_area} km²")

# 3. Count stations per ward (TOD density indicator)
print("\n--- Station counts per ward ---")
ward_gdf['station_count'] = 0
for _, row in ward_gdf.iterrows():
    stations_in = stations[stations.geometry.within(row.geometry)]
    count = len(stations_in)
    ward_gdf.loc[ward_gdf['ward'] == row['ward'], 'station_count'] = count
    if count > 0:
        print(f"  {row['ward']}: {count} stations")

# 4. Calculate population distribution based on TOD
# Core CBD wards (highest density): Chiyoda, Tama, Chuo, Aoi, and Tamade (replacing Nakano)
# These are the TOD cores — highest density around major transit hubs
core_wards = {'Chiyoda', 'Tama', 'Chuo', 'Aoi', 'Tamade'}
# Secondary density wards (good transit, moderate density)
secondary_wards = {'Sugamo', 'Nagata', 'Minato', 'Nishi', 'Higashi', 'Rokumanji', 'Chiyoda'}

# Density tiers (people per km²)
# Tokyo special wards for reference: 6,000-20,000/km²
# Core: ~25,000/km² (TOD core, highest)
# Secondary: ~15,000/km² (good transit)
# Tertiary: ~8,000/km² (moderate transit)
# Outer: ~4,000/km² (limited transit)

density = {}
for _, row in ward_gdf.iterrows():
    w = row['ward']
    n_stations = row['station_count']
    area = row['area_km2']

    if w in core_wards:
        base_density = 25000
    elif n_stations >= 10:
        base_density = 18000
    elif n_stations >= 5:
        base_density = 12000
    elif n_stations >= 2:
        base_density = 8000
    elif n_stations >= 1:
        base_density = 5000
    else:
        base_density = 3000

    # Scale by station density (stations per km²)
    if area > 0:
        station_density = n_stations / area
    else:
        station_density = 0

    # Boost density for areas with high station density
    if station_density > 2:
        base_density *= 1.3
    elif station_density > 1:
        base_density *= 1.15

    density[w] = int(base_density)

# Calculate raw population
raw_pop = {}
for _, row in ward_gdf.iterrows():
    w = row['ward']
    raw_pop[w] = density[w] * row['area_km2']

total_raw = sum(raw_pop.values())

# Scale to match total Okami population
scale_factor = okami_pop / total_raw
print(f"\n--- Population distribution ---")
print(f"  Scale factor: {scale_factor:.4f}")

ward_gdf['population'] = 0
ward_gdf['density_per_km2'] = 0

for _, row in ward_gdf.iterrows():
    w = row['ward']
    pop = int(raw_pop[w] * scale_factor)
    ward_gdf.loc[ward_gdf['ward'] == w, 'population'] = pop
    if row['area_km2'] > 0:
        ward_gdf.loc[ward_gdf['ward'] == w, 'density_per_km2'] = int(pop / row['area_km2'])

# Print results sorted by population
print(f"\n{'Ward':<15} {'Area':>8} {'Stations':>8} {'Pop':>12} {'Density':>10}")
print("-" * 60)
for _, row in ward_gdf.sort_values('population', ascending=False).iterrows():
    print(f"  {row['ward']:<13} {row['area_km2']:>7.1f} {row['station_count']:>8} {row['population']:>12,} {row['density_per_km2']:>9,}/km²")

total_pop = ward_gdf['population'].sum()
print(f"\n  Total population: {total_pop:,} (target: {okami_pop:,})")

# Save
ward_gdf.to_file(ward_path, driver='GPKG')
print(f"\nSaved to: {ward_path}")
