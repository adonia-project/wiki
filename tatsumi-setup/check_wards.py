import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')
print(f"Wards: {len(wards)} rows")
for _, w in wards.iterrows():
    print(f"  {w['ward']:<20s}  pop={w['population']:>10,.0f}  area={w['area_km2']:>6.1f}km2  density={w['density_per_km2']:>6.0f}/km2  stations={w['station_count']}")
print(f"\nTotal population: {wards['population'].sum():,.0f}")
