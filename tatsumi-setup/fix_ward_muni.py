import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(stations_path)
muni = gpd.read_file(muni_gpkg)

# Build municipality lookup
muni_names = {}
for _, row in muni.iterrows():
    muni_names[row['Name']] = row.geometry

# For each station with Unknown ward, find which municipality it's in
updated = 0
for idx, row in stations.iterrows():
    ward = str(row.get('ward', '')).strip()
    if ward == 'Unknown' or ward == '' or ward == 'nan':
        pt = row.geometry
        assigned = None
        for mname, mgeom in muni_names.items():
            if pt.within(mgeom) or pt.touches(mgeom):
                assigned = mname
                break
        if assigned:
            stations.at[idx, 'ward'] = assigned
            updated += 1
        else:
            print(f"  STILL UNKNOWN: {row['name_en']} ({row['line_code']}) at ({pt.x:.4f}, {pt.y:.4f})")

print(f"\nUpdated {updated} stations with municipality names")

# Show ward distribution
print("\nWard/Municipality distribution:")
ward_counts = stations['ward'].value_counts()
for w, c in ward_counts.items():
    print(f"  {w}: {c}")

stations.to_file(stations_path, driver='GPKG')
print(f"\nSaved to: {stations_path}")
