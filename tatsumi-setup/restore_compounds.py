import geopandas as gpd
import sys, math
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)
muni = gpd.read_file(muni_gpkg)

# Build municipality lookup
muni_dict = {}
for _, row in muni.iterrows():
    muni_dict[row['Name']] = row.geometry

# Get municipality for a point
def get_muni(pt):
    for name, geom in muni_dict.items():
        if pt.within(geom) or pt.touches(geom):
            return name
    return 'Unknown'

# For each auto-generated station, check if it's near a geographic feature
# and give it a compound name that makes sense

# Rivers from the Okami article: Kiso, Kashi, Koryu, Garyu, Soryu, Kairyu, Hiryu
# These flow through the city — stations near them should reference the river
river_data = [
    ('Koryu', '広龍', 'Koryu-gawa', '広龍川'),
    ('Garyu', '我龍', 'Garyu-gawa', '我龍川'),
    ('Soryu', '蒼龍', 'Soryu-gawa', '蒼龍川'),
    ('Kairyu', '海龍', 'Kairyu-gawa', '海龍川'),
    ('Hiryu', '飛龍', 'Hiryu-gawa', '飛龍川'),
    ('Kiso', '木曽', 'Kiso-gawa', '木曽川'),
]

# Islands: Tenkyo-jima, Mugishima, Nagashima, Tamashima, Ryubi-jima
island_data = [
    ('Tenkyo', '天鏡', 'Tenkyo-jima', '天鏡島'),
    ('Mugishima', '麦島', 'Mugishima', '麦島'),
    ('Nagashima', '長島', 'Nagashima', '長島'),
    ('Tamashima', '玉島', 'Tamashima', '玉島'),
    ('Ryubi', '竜尾', 'Ryubi-jima', '竜尾島'),
]

# Identify which stations are auto-generated (not original)
# Original station_ids: M01-M42, Z01-Z60, T01-T34, A01-A20, B01-B24, K01-K16, C01, S01-S04, I01-I04
original_ids = set()
for prefix, count in [('M', 42), ('Z', 60), ('T', 34), ('A', 20), ('B', 24), ('K', 16)]:
    for i in range(1, count + 1):
        original_ids.add(f'{prefix}{i:02d}')
original_ids.update(['C01', 'S01', 'S02', 'S03', 'S04', 'I01', 'I02', 'I03', 'I04'])

# For each auto-generated station, figure out a good compound name
# based on its geographic position relative to:
# 1. The nearest original station on the same line
# 2. The nearest river/island
# 3. The municipality it's in
# 4. Its position on the line (first half = Kita/Nishi, second half = Minami/Higashi)

changes = []

for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    if len(line_st) == 0:
        continue
    
    # Get line geometry
    line_row = lines[lines['letter code'].astype(str).str.strip() == lc]
    if len(line_row) == 0:
        continue
    line_geom = line_row.iloc[0].geometry
    
    # Get geographic extent
    lats = [r.geometry.y for _, r in line_st.iterrows()]
    lons = [r.geometry.x for _, r in line_st.iterrows()]
    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)
    lat_range = max_lat - min_lat
    lon_range = max_lon - min_lon
    
    # Get original stations on this line (for reference points)
    orig_on_line = line_st[line_st['station_id'].isin(original_ids)]
    
    for seq_idx, (idx, row) in enumerate(line_st.iterrows()):
        sid = str(row.get('station_id', '')).strip()
        
        # Skip original stations
        if sid in original_ids:
            continue
        
        # Skip airport stations
        name_en = str(row.get('name_en', ''))
        if 'Airport' in name_en:
            continue
        
        # Skip terminus stations (they use municipality names)
        if 'T0' in sid or sid.endswith('T1') or sid.endswith('T2') or sid.endswith('T0'):
            continue
        
        lat = row.geometry.y
        lon = row.geometry.x
        
        # Position fraction along the line (0 = start, 1 = end)
        if len(line_st) > 1:
            pos_frac = seq_idx / (len(line_st) - 1)
        else:
            pos_frac = 0.5
        
        # Determine geographic direction relative to line
        # In southern hemisphere: north = higher lat (less negative), south = lower lat (more negative)
        is_north = lat > (min_lat + max_lat) / 2 if lat_range > 0.005 else False
        is_south = lat < (min_lat + max_lat) / 2 if lat_range > 0.005 else False
        is_east = lon > (min_lon + max_lon) / 2 if lon_range > 0.005 else False
        is_west = lon < (min_lon + max_lon) / 2 if lon_range > 0.005 else False
        
        # Find nearest original station on this line
        nearest_orig = None
        nearest_dist = float('inf')
        for _, orig in orig_on_line.iterrows():
            d = row.geometry.distance(orig.geometry)
            if d < nearest_dist:
                nearest_dist = d
                nearest_orig = orig
        
        # Find the ward/municipality
        ward = str(row.get('ward', ''))
        
        # Decide on a name:
        # 1. If near an original station (< 1km), use a direction + that station name
        # 2. If in a ward with a geographic feature, use feature + suffix
        # 3. If in a suburban municipality, use municipality + suffix
        # 4. Otherwise keep the current single-word name
        
        new_name_en = None
        new_name_jp = None
        
        if nearest_orig is not None and len(nearest_orig) > 0 and nearest_dist < 0.01:  # within ~1km
            orig_name = str(nearest_orig.get('name_en', ''))
            orig_jp = str(nearest_orig.get('name_jp', ''))
            
            # Determine direction relative to the original station
            dlat = lat - nearest_orig.geometry.y
            dlon = lon - nearest_orig.geometry.x
            
            if abs(dlat) > abs(dlon):
                # North-south relationship
                if dlat > 0:  # north of original (higher lat = less negative = north in SH)
                    direction_en = 'Kita'
                    direction_jp = '北'
                else:
                    direction_en = 'Minami'
                    direction_jp = '南'
            else:
                # East-west relationship
                if dlon > 0:
                    direction_en = 'Higashi'
                    direction_jp = '東'
                else:
                    direction_en = 'Nishi'
                    direction_jp = '西'
            
            # Don't add direction if the original name already has one
            if not any(orig_name.startswith(d) for d in ['Higashi', 'Nishi', 'Minami', 'Kita', 'Kami', 'Shimo']):
                new_name_en = f'{direction_en}-{orig_name}'
                new_name_jp = f'{direction_jp}{orig_jp}'
        
        # If no nearby original, check if in a ward with a known geographic feature
        if not new_name_en:
            # Check river proximity — if the station is near a river, use river name
            # We can approximate by checking if the ward is one of the island wards
            island_wards = {
                'Tenkyo': ('Tenkyo', '天鏡'),
                'Mugishima': ('Mugishima', '麦島'),
                'Nagashima': ('Nagashima', '長島'),
                'Tamashima': ('Tamashima', '玉島'),
                'Ryubi': ('Ryubi', '竜尾'),
            }
            
            # Check if ward matches an island
            for island_en, (base_en, base_jp) in island_wards.items():
                if island_en.lower() in ward.lower():
                    # Use a suffix based on position
                    suffixes = [
                        ('-cho', '町'), ('-machi', '町'), ('-dori', '通'),
                        ('-koen', '公園'), ('-guchi', '口'), ('-mae', '前'),
                        ('-bashi', '橋'), ('-gawa', '川'), ('-minami', '南'),
                        ('-higashi', '東'), ('-nishi', '西'), ('-kita', '北'),
                    ]
                    # Pick a suffix based on position (deterministic)
                    suffix_idx = seq_idx % len(suffixes)
                    suf_en, suf_jp = suffixes[suffix_idx]
                    new_name_en = f'{base_en}{suf_en}'
                    new_name_jp = f'{base_jp}{suf_jp}'
                    break
        
        # If still no name, check for suburban municipality
        if not new_name_en and ward not in ['Unknown', 'Okami']:
            # Use municipality name + suffix
            suffixes = [
                ('-cho', '町'), ('-machi', '町'), ('-dori', '通'),
                ('-koen', '公園'), ('-guchi', '口'), ('-mae', '前'),
                ('-bashi', '橋'), ('-gawa', '川'), ('-yama', '山'),
            ]
            suffix_idx = seq_idx % len(suffixes)
            suf_en, suf_jp = suffixes[suffix_idx]
            new_name_en = f'{ward}{suf_en}'
            new_name_jp = f'{ward}{suf_jp}'
        
        # Apply the change if we found a good compound name
        if new_name_en and new_name_en != name_en:
            # Check it's not already used
            if new_name_en not in stations['name_en'].values:
                changes.append((idx, sid, name_en, new_name_en, str(row.get('name_jp', '')), new_name_jp))

# Apply changes
for idx, sid, old_en, new_en, old_jp, new_jp in changes:
    stations.at[idx, 'name_en'] = new_en
    stations.at[idx, 'name_jp'] = new_jp
    print(f'  {sid}: {old_en} -> {new_en}')

print(f'\nRestored {len(changes)} compound names')
print(f'Total stations: {len(stations)}')
stations.to_file(path, driver='GPKG')
print('Saved')
