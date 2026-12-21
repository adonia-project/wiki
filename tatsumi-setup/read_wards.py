import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

wards = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')
print(f"Wards: {len(wards)}")
print(f"Columns: {list(wards.columns)}")
print(f"CRS: {wards.crs}")
for _, row in wards.iterrows():
    b = row.geometry.bounds
    name = row['ward']
    print(f"  {name}: area={row.geometry.area:.6f} deg2, bounds=({b[0]:.3f}-{b[2]:.3f}, {b[1]:.3f}-{b[3]:.3f})")
