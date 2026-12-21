import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

rivers = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\OKAIKEN PHYSICAL MAP\OKAIKEN_RIVERS_NAMED.gpkg')
rivers = rivers.to_crs('EPSG:4326')
okami_rivers = rivers.cx[158.0:158.4, -16.8:-16.6]
print(f"Rivers near Okami: {len(okami_rivers)}")
for _, row in okami_rivers.iterrows():
    bounds = row.geometry.bounds
    print(f"  {row['name']} ({row['kanji']}) - {row['length_km']}km")
    print(f"    bounds: lon {bounds[0]:.3f}-{bounds[2]:.3f}, lat {bounds[1]:.3f}-{bounds[3]:.3f}")

# Also check the Okami municipal boundary shape
muni = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg')
okami = muni[muni['Name'] == 'Okami'].iloc[0]
b = okami.geometry.bounds
print(f"\nOkami boundary: lon {b[0]:.3f}-{b[2]:.3f}, lat {b[1]:.3f}-{b[3]:.3f}")
print(f"Okami area: {okami.geometry.area:.6f} deg2")

# Check if the boundary has multiple parts (islands)
geom = okami.geometry
if geom.geom_type == 'MultiPolygon':
    print(f"MultiPolygon with {len(geom.geoms)} parts")
    for i, part in enumerate(geom.geoms):
        pb = part.bounds
        print(f"  Part {i}: lon {pb[0]:.3f}-{pb[2]:.3f}, lat {pb[1]:.3f}-{pb[3]:.3f}, area {part.area:.6f}")
elif geom.geom_type == 'Polygon':
    print("Single polygon")
