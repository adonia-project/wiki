import geopandas as gpd
import sys, math, re
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

peaks_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\PEAKS NOT STALE.gpkg'
peaks = gpd.read_file(peaks_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

okami_chuo = None
for _, row in or_stations.iterrows():
    if str(row.get('name_en', '')).strip() == 'Okami Chuo':
        okami_chuo = row.geometry
        break

# Find ALL stations with "hama" anywhere in the name (not just suffix)
# Skip hubs
print("=== ALL STATIONS CONTAINING 'hama' ===\n")

for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if row.get('is_hub'):
        continue
    if 'hama' not in name.lower():
        continue
    
    pt = row.geometry
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    d_center = dist_km(pt, okami_chuo) if okami_chuo else 0
    
    # Distance to nearest peak
    min_peak_d = 999
    for _, prow in peaks.iterrows():
        d = dist_km(pt, prow.geometry)
        if d < min_peak_d:
            min_peak_d = d
    
    # Determine if this should be replaced
    # If d_center > 20km (well outside the city) and near mountains, replace
    # If d_center < 15km (near coast/river delta), might be OK
    should_replace = d_center > 20 and min_peak_d < 15
    
    status = "REPLACE" if should_replace else "borderline" if d_center > 15 else "near city (probably OK)"
    
    print(f"  {line:45s} s{seq:02d}  {name:30s}  d={d_center:.1f}km  peak={min_peak_d:.1f}km  {status}")

# Now do the replacement: replace ALL "hama" with "hara" for stations >20km from center
# This is for private railways only, non-hub stations
print("\n=== REPLACING hama -> hara ===\n")

replaced = 0
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    if 'hama' not in name.lower():
        continue
    
    pt = row.geometry
    d_center = dist_km(pt, okami_chuo) if okami_chuo else 0
    
    # Only replace for stations far from the city center (inland)
    if d_center > 20:
        new_name = name.replace('hama', 'hara').replace('Hama', 'Hara')
        old_jp = str(stations.at[idx, 'name_jp'] or '').strip()
        new_jp = old_jp.replace('浜', '原')
        
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:45s} s{seq:02d}  {name} -> {new_name}")
        stations.at[idx, 'name_en'] = new_name
        stations.at[idx, 'name_jp'] = new_jp
        replaced += 1

# Also check stations 15-20km from center that are near mountains
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        continue
    
    name = str(row.get('name_en', '')).strip()
    if 'hama' not in name.lower():
        continue
    
    pt = row.geometry
    d_center = dist_km(pt, okami_chuo) if okami_chuo else 0
    
    if 15 < d_center <= 20:
        # Check if near mountain
        min_peak_d = 999
        for _, prow in peaks.iterrows():
            d = dist_km(pt, prow.geometry)
            if d < min_peak_d:
                min_peak_d = d
        
        if min_peak_d < 15:
            new_name = name.replace('hama', 'hara').replace('Hama', 'Hara')
            old_jp = str(stations.at[idx, 'name_jp'] or '').strip()
            new_jp = old_jp.replace('浜', '原')
            
            line = str(row.get('line_name', '')).strip()
            seq = int(row.get('sequence', 0))
            print(f"  {line:45s} s{seq:02d}  {name} -> {new_name}  (borderline, near peak {min_peak_d:.1f}km)")
            stations.at[idx, 'name_en'] = new_name
            stations.at[idx, 'name_jp'] = new_jp
            replaced += 1

# Check remaining hama stations
print(f"\n=== REMAINING hama STATIONS ===\n")
remaining = 0
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if row.get('is_hub'):
        continue
    if 'hama' in name.lower():
        pt = row.geometry
        d_center = dist_km(pt, okami_chuo) if okami_chuo else 0
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:45s} s{seq:02d}  {name:30s}  d={d_center:.1f}km")
        remaining += 1

print(f"\n  Remaining: {remaining}")
print(f"  Replaced: {replaced}")

stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"  Saved to {stations_path}")
