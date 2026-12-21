import geopandas as gpd
import pandas as pd
import sys, math
from shapely.geometry import Point
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path)
muni = gpd.read_file(muni_gpkg)

print(f"Loaded {len(stations)} stations, {len(lines)} lines")

# ============================================================
# 1. FIND LINE INTERSECTIONS AND ADD HUB STATIONS
# ============================================================

print("\n=== LINE INTERSECTIONS ===")

# Find all pairwise line intersections
hub_threshold = 0.003  # ~300m — if lines come within this, it's a potential hub
intersections = []

for i, line1 in lines.iterrows():
    for j, line2 in lines.iterrows():
        if i >= j:
            continue
        lc1 = str(line1['letter code']).strip()
        lc2 = str(line2['letter code']).strip()

        # Check if lines intersect or come close
        g1 = line1.geometry
        g2 = line2.geometry

        # Find intersection points
        crossing = g1.intersection(g2)
        if not crossing.is_empty:
            if crossing.geom_type == 'Point':
                intersections.append((lc1, lc2, crossing))
            elif crossing.geom_type == 'MultiPoint':
                for pt in crossing.geoms:
                    intersections.append((lc1, lc2, pt))
            elif crossing.geom_type == 'GeometryCollection':
                for geom in crossing.geoms:
                    if geom.geom_type == 'Point':
                        intersections.append((lc1, lc2, geom))
        else:
            # Check if lines come within hub_threshold
            dist = g1.distance(g2)
            if dist < hub_threshold and dist > 0:
                # Find nearest points
                p1, p2 = nearest_points(g1, g2)
                midpoint = Point((p1.x + p2.x) / 2, (p1.y + p2.y) / 2)
                intersections.append((lc1, lc2, midpoint))

print(f"Found {len(intersections)} line intersections")

# For each intersection, check if a station already exists nearby
# If not, add a hub station on each line at that point
existing_stations = stations.copy()
new_hub_stations = []

for lc1, lc2, pt in intersections:
    # Check if any existing station is within 200m of this point
    nearby_existing = False
    for _, st in existing_stations.iterrows():
        if st.geometry.distance(pt) < 0.002:  # ~200m
            nearby_existing = True
            break

    if not nearby_existing:
        # Need to add a station on each line at this point
        for lc in [lc1, lc2]:
            # Get the line geometry
            line_row = lines[lines['letter code'].astype(str).str.strip() == lc]
            if len(line_row) == 0:
                continue
            line_geom = line_row.iloc[0].geometry

            # Snap to the line
            snapped = nearest_points(line_geom, pt)[0]

            # Check if a station already exists on this line near this point
            line_stations = existing_stations[existing_stations['line_code'].astype(str).str.strip() == lc]
            has_station = False
            for _, st in line_stations.iterrows():
                if st.geometry.distance(snapped) < 0.002:
                    has_station = True
                    break

            if not has_station:
                # Find ward/municipality
                ward = 'Unknown'
                for _, mrow in muni.iterrows():
                    if snapped.within(mrow.geometry) or snapped.touches(mrow.geometry):
                        ward = mrow['Name']
                        break

                # Get max sequence for this line
                line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
                max_seq = int(line_st['sequence'].max()) if len(line_st) > 0 else 0

                # Generate hub name based on the other line
                other_lc = lc2 if lc == lc1 else lc1
                hub_name = f"{lc}-{other_lc} Intersection"

                new_hub_stations.append({
                    'station_id': f"{lc}H{max_seq+1:02d}",
                    'name_en': hub_name,
                    'name_jp': f"{lc}-{other_lc}交点",
                    'line_code': lc,
                    'sequence': max_seq + 1,
                    'ward': ward,
                    'geometry': snapped
                })
                print(f"  HUB: {hub_name} on line {lc} at ({snapped.x:.4f}, {snapped.y:.4f}) — {ward}")

print(f"\nAdded {len(new_hub_stations)} hub stations")

# ============================================================
# 2. REMOVE DUPLICATE AIRPORT-AREA STATIONS
# ============================================================

print("\n=== AIRPORT STATION CLEANUP ===")
# Keep only the 2 designated airport stations (T1 and T2)
# Remove any other stations that are very close to the airport coordinates
airport_t1 = Point(158.265385, -16.667177)
airport_t2 = Point(158.260942, -16.662468)

to_remove = []
for idx, row in stations.iterrows():
    name_en = str(row.get('name_en', ''))
    sid = str(row.get('station_id', ''))

    # Keep the designated airport stations
    if 'Okami-Tobu Airport' in name_en:
        continue

    # Remove stations within 500m of airport that aren't the designated ones
    d1 = row.geometry.distance(airport_t1)
    d2 = row.geometry.distance(airport_t2)
    if d1 < 0.005 or d2 < 0.005:  # within ~500m
        to_remove.append(idx)
        print(f"  REMOVE: {sid} {name_en} at ({row.geometry.x:.4f}, {row.geometry.y:.4f}) — too close to airport")

stations = stations.drop(to_remove).reset_index(drop=True)
print(f"Removed {len(to_remove)} duplicate airport-area stations")

# ============================================================
# 3. REMOVE TOYOZAWA AND AIZAWA REFERENCES
# ============================================================

print("\n=== REMOVING TOYOZAWA/AIZAWA REFERENCES ===")
toyozawa_replacements = [
    ('Toyozawa', 'Toyogawa'),  # use a different name
    ('豊沢', '豊川'),
]
aizawa_replacements = [
    ('Aizawa', 'Aizawa-cho'),  # actually, just remove these entirely
    ('相沢', '合沢'),
]

rename_count = 0
for idx, row in stations.iterrows():
    name_en = str(row.get('name_en', ''))
    name_jp = str(row.get('name_jp', ''))
    changed = False

    if 'Toyozawa' in name_en:
        name_en = name_en.replace('Toyozawa', 'Toyogawa')
        changed = True
    if '豊沢' in name_jp:
        name_jp = name_jp.replace('豊沢', '豊川')
        changed = True
    if 'Aizawa' in name_en:
        name_en = name_en.replace('Aizawa', 'Aigawa')
        changed = True
    if '相沢' in name_jp:
        name_jp = name_jp.replace('相沢', '合沢')
        changed = True

    if changed:
        stations.at[idx, 'name_en'] = name_en
        stations.at[idx, 'name_jp'] = name_jp
        rename_count += 1
        print(f"  {row['station_id']}: {row['name_en']} -> {name_en}")

print(f"Renamed {rename_count} stations")

# ============================================================
# 4. FIX TERMINUS NAMES
# ============================================================

print("\n=== FIXING TERMINUS NAMES ===")
# Give terminus stations proper names instead of "C-End" etc.
terminus_names = {
    'C': ('Okami Chuo', '大紙中央'),
    'S': ('Kawauchi', '河内'),
    'N': ('Shigenobu', '重信'),
    'I': ('Mitsu-Minato', '三津港'),
    'D': ('Karasaki', '唐崎'),
}

for idx, row in stations.iterrows():
    name_en = str(row.get('name_en', ''))
    sid = str(row.get('station_id', ''))
    for lc, (new_en, new_jp) in terminus_names.items():
        if name_en == f"{lc}-End" or 'End' in name_en:
            stations.at[idx, 'name_en'] = new_en
            stations.at[idx, 'name_jp'] = new_jp
            print(f"  {sid}: {name_en} -> {new_en} ({new_jp})")
            break

# ============================================================
# 5. COMBINE AND SAVE
# ============================================================

if new_hub_stations:
    new_gdf = gpd.GeoDataFrame(new_hub_stations, crs='EPSG:4326')
    stations = pd.concat([stations, new_gdf], ignore_index=True)
    stations = gpd.GeoDataFrame(stations, crs='EPSG:4326')

print(f"\n=== FINAL ===")
print(f"Total stations: {len(stations)}")
print(f"Hub stations added: {len(new_hub_stations)}")
print(f"Airport duplicates removed: {len(to_remove)}")
print(f"Toyozawa/Aizawa renamed: {rename_count}")

stations.to_file(stations_path, driver='GPKG')
print(f"Saved to: {stations_path}")
