import geopandas as gpd
import pandas as pd
import json, sys, random, math
from shapely.geometry import Point
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path)
muni = gpd.read_file(muni_gpkg)

# Build municipality lookup
muni_lookup = []
for _, row in muni.iterrows():
    muni_lookup.append((row['Name'], row.geometry))

def get_muni_for_point(point):
    for mname, mgeom in muni_lookup:
        if point.within(mgeom) or point.touches(mgeom):
            return mname
    return None

# Lines that need terminus stations
lines_to_check = ['C', 'S', 'I', 'N', 'H', 'D', 'P']

# Japanese name mapping for municipalities
muni_jp = {
    'Mitsu-Minato': '三津港', 'Hojo': '北条', 'Shigenobu': '重信', 'Kawauchi': '河内',
    'Tobe': '砥部', 'Masaki': '松前', 'Yuyama': '友山', 'Dogo': '道後',
    'Takanoko': '高野子', 'Kume': '久米', 'Habu': '生月', 'Ishite': '石手',
    'Takahama': '高浜', 'Oka': '岡', 'Karasaki': '唐崎', 'Sugisawa': '杉沢',
    'Asami': '浅海', 'Iwaida': '岩井田', 'Gomyo': '五明', 'Iwagami': '岩神',
    'Mihata': '三旗', 'Yodo': '淀', 'Chichijima': '父島', 'Hahajima': '母島',
    'Ioto': '硫黄島', 'Nishinoshima': '西ノ島', 'Minamitorishima': '南鳥島',
    'Mukojima': '向島', 'Ototojima': '弟島', 'Anijima': '兄島', 'Meijima': '明島',
    'Imotojima': '妹島', 'Minamijima': '南島', 'Okinotorishima': '沖ノ鳥島',
}

# Check each line for missing terminus stations
new_stations = []
for _, line_row in lines.iterrows():
    lc = str(line_row['letter code']).strip()
    if lc not in lines_to_check:
        continue

    line_geom = line_row.geometry
    coords = list(line_geom.coords)
    start_pt = Point(coords[0])
    end_pt = Point(coords[-1])

    # Get existing stations on this line
    line_stations = stations[stations['line_code'].astype(str).str.strip() == lc]
    max_seq = line_stations['sequence'].max() if len(line_stations) > 0 else 0

    # Check if there's a station near the start
    start_has_station = False
    for _, st in line_stations.iterrows():
        if st.geometry.distance(start_pt) < 0.005:  # ~500m
            start_has_station = True
            break

    # Check if there's a station near the end
    end_has_station = False
    for _, st in line_stations.iterrows():
        if st.geometry.distance(end_pt) < 0.005:
            end_has_station = True
            break

    # Add missing terminus stations
    if not start_has_station:
        muni_name = get_muni_for_point(start_pt)
        if muni_name and muni_name != 'Okami':
            # Name based on municipality/town
            jp = muni_jp.get(muni_name, muni_name)
            name_en = f"{muni_name}"
            name_jp = jp
        else:
            name_en = f"{lc}-Start"
            name_jp = f"{lc}起点"
        max_seq += 1
        new_stations.append({
            'station_id': f"{lc}S{max_seq:02d}",
            'name_en': name_en,
            'name_jp': name_jp,
            'line_code': lc,
            'sequence': 0,  # terminus at start
            'ward': muni_name or 'Unknown',
            'geometry': start_pt
        })
        print(f"  {lc} START: {name_en} ({name_jp}) — {muni_name}")

    if not end_has_station:
        muni_name = get_muni_for_point(end_pt)
        if muni_name and muni_name != 'Okami':
            jp = muni_jp.get(muni_name, muni_name)
            name_en = f"{muni_name}"
            name_jp = jp
        else:
            name_en = f"{lc}-End"
            name_jp = f"{lc}終点"
        max_seq += 1
        new_stations.append({
            'station_id': f"{lc}E{int(max_seq):02d}",
            'name_en': name_en,
            'name_jp': name_jp,
            'line_code': lc,
            'sequence': max_seq,
            'ward': muni_name or 'Unknown',
            'geometry': end_pt
        })
        print(f"  {lc} END: {name_en} ({name_jp}) — {muni_name}")

# Now rename stations that are in suburban municipalities to use the town name
# For each station outside Okami, if its name doesn't already reference the town,
# prepend or replace with the town name
print("\n=== RENAMING SUBURBAN STATIONS ===")
renamed = 0
for idx, row in stations.iterrows():
    ward = str(row.get('ward', '')).strip()
    if ward and ward != 'Okami' and ward in muni_jp:
        muni_name = ward
        jp = muni_jp[muni_name]
        name_en = row['name_en']
        name_jp = row['name_jp']

        # If the station name doesn't already contain the town name, rename it
        if muni_name.lower() not in name_en.lower():
            # Use town name + suffix pattern
            suffixes_en = ['-cho', '-machi', '-dori', '-koen', '-guchi', '-mae', '-bashi', '-gawa', '-yama', '-minami', '-higashi', '-nishi', '-kita']
            suffixes_jp = ['町', '通', '公園', '口', '前', '橋', '川', '山', '南', '東', '西', '北']

            # Pick a suffix based on position (deterministic)
            suffix_idx = (idx + len(name_en)) % len(suffixes_en)
            suf_en = suffixes_en[suffix_idx]
            suf_jp = suffixes_jp[suffix_idx % len(suffixes_jp)]

            new_name_en = f"{muni_name}{suf_en}"
            new_name_jp = f"{jp}{suf_jp}"

            # Make sure it's unique
            existing_names = set(stations['name_en'].values)
            if new_name_en not in existing_names:
                stations.at[idx, 'name_en'] = new_name_en
                stations.at[idx, 'name_jp'] = new_name_jp
                renamed += 1
                if renamed <= 20:  # Show first 20
                    print(f"  {row['line_code']}{int(row['sequence']):02d}: {name_en} -> {new_name_en} ({new_name_jp})")

print(f"  ... ({renamed} total renamed)")

# Add terminus stations
if new_stations:
    new_gdf = gpd.GeoDataFrame(new_stations, crs='EPSG:4326')
    stations = pd.concat([stations, new_gdf], ignore_index=True) if 'pd' in dir() else gpd.GeoDataFrame(pd.concat([stations, new_gdf], ignore_index=True), crs='EPSG:4326')

import pandas as pd
stations = pd.concat([gpd.read_file(stations_path), gpd.GeoDataFrame(new_stations, crs='EPSG:4326')], ignore_index=True)
stations = gpd.GeoDataFrame(stations, crs='EPSG:4326')

print(f"\nTotal stations: {len(stations)}")
print(f"Terminus stations added: {len(new_stations)}")
print(f"Suburban stations renamed: {renamed}")

stations.to_file(stations_path, driver='GPKG')
print(f"Saved to: {stations_path}")
