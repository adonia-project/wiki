import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Load ward data
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
wards = gpd.read_file(wards_path)
print(f"=== OKAMI WARDS ===\n")
for _, row in wards.iterrows():
    ward = str(row.get('ward', '')).strip()
    print(f"  {ward:20s}  ({row.geometry.centroid.x:.4f}, {row.geometry.centroid.y:.4f})")

# Find the Okami station (Loop Line s14)
print(f"\n=== OKAMI STATION -> WARD ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Okami':
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        pt = row.geometry
        print(f"  Station: {line} s{seq:02d}  Okami  ({pt.x:.4f}, {pt.y:.4f})")
        
        for _, wrow in wards.iterrows():
            if wrow.geometry.contains(pt):
                ward = str(wrow.get('ward', '')).strip()
                print(f"  -> Ward: {ward}")
                break
        else:
            # Find nearest ward
            best_d = 999
            best_ward = ''
            for _, wrow in wards.iterrows():
                ward_geom = wrow.geometry
                d = pt.distance(ward_geom)
                if d < best_d:
                    best_d = d
                    best_ward = str(wrow.get('ward', '')).strip()
            print(f"  -> Nearest ward: {best_ward} (distance={best_d:.4f})")
