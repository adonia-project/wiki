import geopandas as gpd
import pandas as pd
import sys
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(path)
wards = gpd.read_file(wards_path)
muni = gpd.read_file(muni_gpkg)

# Original station IDs — never rename
original_prefixes = {'M', 'Z', 'T', 'A', 'B', 'K'}
original_special = {'C01', 'S01', 'S02', 'S03', 'S04', 'I01', 'I02', 'I03', 'I04', 'R01'}

def is_original(sid):
    s = str(sid).strip()
    if s in original_special:
        return True
    if len(s) >= 3 and s[0] in original_prefixes and s[1:3].isdigit():
        return True
    return False

# Collect all ward names
ward_names = list(wards['ward'].unique())
print(f"Wards: {ward_names}")

# Collect all municipality names
muni_names = list(muni['Name'].unique())
print(f"Municipalities: {muni_names}")

# For each ward/municipality, check if a station already has that name
station_names = set(str(row.get('name_en', '')).strip() for _, row in stations.iterrows())

missing_ward_names = []
for w in ward_names:
    if w not in station_names:
        missing_ward_names.append(('ward', w))

missing_muni_names = []
for m in muni_names:
    if m not in station_names and m != 'Okami':
        missing_muni_names.append(('muni', m))

print(f"\nWards missing their name as a station: {missing_ward_names}")
print(f"Municipalities missing their name as a station: {missing_muni_names}")

# For each missing ward/muni, find the most central station in that area and rename it
renamed = 0
for area_type, area_name in missing_ward_names + missing_muni_names:
    if area_type == 'ward':
        area_geom = wards[wards['ward'] == area_name].iloc[0].geometry
    else:
        area_geom = muni[muni['Name'] == area_name].iloc[0].geometry
    
    centroid = area_geom.centroid
    
    # Find stations in this area
    in_area = stations[stations.geometry.within(area_geom)]
    if len(in_area) == 0:
        # Find nearest station to centroid
        in_area = stations.copy()
        in_area['dist'] = stations.geometry.distance(centroid)
        in_area = in_area.sort_values('dist').head(5)
    
    # Find the station closest to centroid that is NOT original
    best = None
    best_dist = 999
    for idx, row in in_area.iterrows():
        sid = str(row.get('station_id', '')).strip()
        if is_original(sid):
            continue
        d = row.geometry.distance(centroid)
        if d < best_dist:
            best_dist = d
            best = idx
    
    if best is not None:
        old_name = str(stations.at[best, 'name_en'])
        stations.at[best, 'name_en'] = area_name
        stations.at[best, 'name_jp'] = area_name
        renamed += 1
        print(f"  {area_name}: {stations.at[best, 'station_id']} ({old_name} -> {area_name})")
    else:
        # All stations in area are original — check if any already has the name
        for idx, row in in_area.iterrows():
            name = str(row.get('name_en', ''))
            if area_name in name:
                break
        else:
            print(f"  {area_name}: NO non-original station available (all originals)")

print(f"\nRenamed {renamed} stations to carry ward/town names")

# Now check for duplicates on same line
print("\n=== CHECKING DUPLICATES ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        for _, row in dups.sort_values('name_en').iterrows():
            sid = str(row.get('station_id', '')).strip()
            orig = "ORIG" if is_original(sid) else "GEN"
            print(f"  {lc}: {row['name_en']} ({sid}) [{orig}]")

# Fix sequences
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

print(f"\nTotal stations: {len(stations)}")
stations.to_file(path, driver='GPKG')
print("Saved")
