import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# Load wards
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)

# Load all stations
or_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

# Count stations per ward
print("=== RECOUNTING STATIONS PER WARD ===\n")
print(f"{'Ward':<15s} {'Area_km2':>8s} {'Pop':>10s} {'OR':>4s} {'Metro':>5s} {'Priv':>4s} {'Total':>5s} {'Lines':>5s} {'Density':>8s}")
print("-" * 75)

for idx, wrow in wards.iterrows():
    ward = str(wrow.get('ward', '')).strip()
    area = float(wrow.get('area_km2', 0) or 0)
    pop = int(wrow.get('population', 0) or 0)
    wgeom = wrow.geometry
    
    or_count = 0
    metro_count = 0
    private_count = 0
    lines = set()
    
    for _, srow in or_stations.iterrows():
        if wgeom.contains(srow.geometry):
            or_count += 1
            lines.add(str(srow.get('line_name', '')).strip())
    
    for _, srow in metro_stations.iterrows():
        if wgeom.contains(srow.geometry):
            metro_count += 1
            lid = str(srow.get('line_id', '')).strip()
            if lid:
                lines.add(lid)
    
    for _, srow in private_stations.iterrows():
        if wgeom.contains(srow.geometry):
            private_count += 1
            lines.add(str(srow.get('line_name', '')).strip())
    
    total = or_count + metro_count + private_count
    density = pop / area if area > 0 else 0
    
    print(f"{ward:<15s} {area:>8.1f} {pop:>10,} {or_count:>4d} {metro_count:>5d} {private_count:>4d} {total:>5d} {len(lines):>5d} {density:>8,.0f}")
    
    # Update the ward data
    wards.at[idx, 'station_count'] = total
    wards.at[idx, 'density_per_km2'] = round(density, 1)

# Save updated wards
wards.to_file(wards_path, driver='GPKG')
print(f"\n  Updated and saved to {wards_path}")

# Summary
print(f"\n=== SUMMARY ===")
total_pop = sum(int(w.get('population', 0) or 0) for _, w in wards.iterrows())
total_area = sum(float(w.get('area_km2', 0) or 0) for _, w in wards.iterrows())
total_stations = sum(int(w.get('station_count', 0) or 0) for _, w in wards.iterrows())
print(f"  Total population: {total_pop:,}")
print(f"  Total area: {total_area:.1f} km²")
print(f"  Total stations in wards: {total_stations}")
print(f"  Overall density: {total_pop/total_area:,.0f}/km²")
