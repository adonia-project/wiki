import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# Load wards with all columns
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)

print("=== CURRENT WARD DATA ===\n")
print(f"{'Ward':<15s} {'Area_km2':>10s} {'Population':>12s} {'Density':>10s} {'Stations':>8s}")
print("-" * 60)
for _, row in wards.iterrows():
    ward = str(row.get('ward', '')).strip()
    area = row.get('area_km2', 0)
    pop = row.get('population', 0)
    dens = row.get('density_per_km2', 0)
    st = row.get('station_count', 0)
    print(f"{ward:<15s} {area:>10.1f} {pop:>12,} {dens:>10,.0f} {st:>8}")

# Load OK-01 municipality borders
print("\n\n=== OK-01 MUNICIPALITY BORDERS (Okami Metropolis Prefecture) ===\n")
mun_path = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data\municipality_borders\OK-01.gpkg'
muns = gpd.read_file(mun_path)

print(f"{'Name':<20s} {'Population':>12s} {'Area_km2':>10s} {'Density':>10s}")
print("-" * 55)
total_pop = 0
total_area = 0
for _, row in muns.iterrows():
    name = str(row.get('Name', '')).strip()
    pop = int(row.get('Okaiken_Cities_Table_Population', 0) or 0)
    area = float(row.get('area_km2', 0) or 0)
    dens = float(row.get('density', 0) or 0)
    print(f"{name:<20s} {pop:>12,} {area:>10.1f} {dens:>10,.0f}")
    total_pop += pop
    total_area += area

print(f"\n{'TOTAL':<20s} {total_pop:>12,} {total_area:>10.1f} {total_pop/total_area:>10,.0f}")

# Check if the Okami city polygon contains the wards
okami_poly = None
for _, row in muns.iterrows():
    if str(row.get('Name', '')).strip() == 'Okami':
        okami_poly = row.geometry
        break

if okami_poly:
    print(f"\n=== CHECKING IF WARDS ARE INSIDE OKAMI CITY ===\n")
    for _, wrow in wards.iterrows():
        ward = str(wrow.get('ward', '')).strip()
        wgeom = wrow.geometry
        # Check if ward centroid is inside Okami city
        centroid = wgeom.centroid
        inside = okami_poly.contains(centroid)
        print(f"  {ward:<15s} centroid inside Okami: {inside}")
