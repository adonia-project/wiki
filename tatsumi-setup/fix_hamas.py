import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

# Load peaks
peaks_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\PEAKS NOT STALE.gpkg'
peaks = gpd.read_file(peaks_path)

# Load lakes
lakes_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\LAKES NOT STALE.gpkg'
lakes = gpd.read_file(lakes_path)

# Load rivers
rivers_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\RIVERS NOT STALE.gpkg'
rivers = gpd.read_file(rivers_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Get Okami Chuo
okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

# Find all stations with -hama in the name
print("=== STATIONS WITH -hama ===\n")

hama_stations = []
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'hama' in name.lower() and not row.get('is_hub'):
        pt = row.geometry
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        d_center = dist_km(pt, okami_chuo) if okami_chuo else 0
        
        # Check distance to nearest coast (rough: nearest peak is inland, so distance from peaks inversely indicates coast)
        # Check distance to nearest river (hama should be near water)
        min_river_d = 999
        for _, rrow in rivers.iterrows():
            d = pt.distance(rrow.geometry) * 111.0
            if d < min_river_d:
                min_river_d = d
        
        # Check distance to nearest lake
        min_lake_d = 999
        for _, lrow in lakes.iterrows():
            d = pt.distance(lrow.geometry) * 111.0
            if d < min_lake_d:
                min_lake_d = d
        
        # Check distance to nearest peak (mountain)
        min_peak_d = 999
        for _, prow in peaks.iterrows():
            d = dist_km(pt, prow.geometry)
            if d < min_peak_d:
                min_peak_d = d
        
        # Determine if this is coastal, riverside, or inland
        # If far from any water and near mountains, it shouldn't be -hama
        near_water = min_river_d < 2 or min_lake_d < 5
        near_mountain = min_peak_d < 10
        
        status = ""
        if not near_water and near_mountain:
            status = " *** INLAND/MOUNTAIN - REPLACE WITH -hara ***"
        elif not near_water:
            status = " ** INLAND - CHECK **"
        else:
            status = " (near water - OK)"
        
        print(f"  {line:45s} s{seq:02d}  {name:30s}  d={d_center:.1f}km  river={min_river_d:.1f}km  lake={min_lake_d:.1f}km  peak={min_peak_d:.1f}km{status}")
        
        hama_stations.append((idx, name, line, seq, not near_water and near_mountain))

# Now replace -hama with -hara for inland/mountain stations
print(f"\n=== REPLACING -hama WITH -hara FOR INLAND STATIONS ===\n")

replaced = 0
for idx, name, line, seq, should_replace in hama_stations:
    if should_replace:
        new_name = name.replace('-hama', '-hara').replace('hama', 'hara')
        # Also update kanji
        old_jp = str(stations.at[idx, 'name_jp'] or '').strip()
        new_jp = old_jp.replace('浜', '原')
        
        print(f"  {line:45s} s{seq:02d}  {name} -> {new_name}  ({old_jp} -> {new_jp})")
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_jp
        replaced += 1

print(f"\n  Replaced {replaced} stations")

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"  Saved to {stations_path}")
