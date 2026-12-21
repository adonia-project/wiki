import geopandas as gpd
from shapely.geometry import Point
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Find Okami Chuo for distance reference
okami_chuo_pt = None
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Okami Chuo':
        okami_chuo_pt = row.geometry
        break

# Fill in the Tokuyama Hirao Airport station
for idx, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    if line == 'OR Tokuyama Hirao Airport Line':
        pt = row.geometry
        # Calculate distance from Okami Chuo
        if okami_chuo_pt:
            dx = (pt.x - okami_chuo_pt.x) * 106.5
            dy = (pt.y - okami_chuo_pt.y) * 111.0
            dist = math.sqrt(dx**2 + dy**2)
        else:
            dist = 0
        
        # Find max station_id
        max_id = stations['station_id'].max()
        
        stations.at[idx, 'station_id'] = max_id + 1 if not math.isnan(max_id) else 284
        stations.at[idx, 'dist_from_chuo_km'] = round(dist, 1)
        stations.at[idx, 'is_hub'] = False
        stations.at[idx, 'hub_info'] = None
        stations.at[idx, 'metro_interchange'] = None
        stations.at[idx, 'shinkansen_interchange'] = None
        stations.at[idx, 'or_interchange'] = None
        
        print(f"  Tokuyama Hirao Airport:")
        print(f"    station_id = {int(stations.at[idx, 'station_id'])}")
        print(f"    dist_from_chuo_km = {dist:.1f}")
        print(f"    is_hub = False")

# Now verify all fields are filled
print("\n=== FIELD FILL CHECK ===\n")
cols = [c for c in stations.columns if c != 'geometry']
for col in cols:
    total = len(stations)
    filled = stations[col].notna().sum()
    empty = total - filled
    status = "OK" if empty == 0 else f"EMPTY={empty}"
    print(f"  {col:30s}  filled={filled:3d}/{total}  {status}")

# Also check: the shinkansen_interchange field — should it be updated for stations
# near Shinkansen stations that we renamed?
# Let's check all stations with shinkansen_interchange
print("\n=== SHINKANSEN INTERCHANGE STATIONS ===\n")
for _, row in stations.iterrows():
    sk = str(row.get('shinkansen_interchange', '')).strip()
    if sk and sk != 'None' and sk != 'nan':
        name = str(row.get('name_en', '')).strip()
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:40s} s{seq:02d}  {name:30s}  shinkansen={sk}")

# Also check: hub_info field — does it reference old station names?
print("\n=== HUB INFO FIELD (sample) ===\n")
count = 0
for _, row in stations.iterrows():
    hub_info = str(row.get('hub_info', '')).strip()
    if hub_info and hub_info != 'None' and hub_info != 'nan' and count < 10:
        name = str(row.get('name_en', '')).strip()
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:40s} s{seq:02d}  {name:30s}  hub_info={hub_info}")
        count += 1

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
