import geopandas as gpd
import pandas as pd
import sys
from shapely.geometry import Point
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path)
muni = gpd.read_file(muni_gpkg)

# Terminus names based on the municipality at the line endpoint
# Use the municipality name + a suffix, or a geographic name
# For lines that already have named terminus stations, skip them
line_terminus_names = {
    # (line_code, 'start'/'end'): (name_en, name_jp)
    # These are based on the municipality at the endpoint
    ('M', 'end'): ('Okada', '岡田'),  # already exists as M42
    ('T', 'start'): ('Tedori Chuo', '手取中央'),  # already exists as T01
    ('T', 'end'): None,  # need to figure out
    ('C', 'end'): None,
    ('A', 'end'): None,
    ('S', 'start'): None,
    ('S', 'end'): None,
    ('N', 'end'): None,
    ('H', 'end'): None,
    ('I', 'end'): None,
    ('K', 'end'): None,
    ('D', 'end'): None,
    ('G', 'start'): None,
    ('G', 'end'): None,
}

# For each line, check if terminus stations exist at both ends
# If not, add a terminus station at the line endpoint
new_stations = []

for _, line_row in lines.iterrows():
    lc = str(line_row['letter code']).strip()
    line_geom = line_row.geometry
    line_start = Point(line_geom.coords[0])
    line_end = Point(line_geom.coords[-1])
    
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    if len(line_st) == 0:
        # No stations at all — add both terminus stations
        for position, point in [('start', line_start), ('end', line_end)]:
            # Find municipality
            ward = 'Unknown'
            for _, mrow in muni.iterrows():
                if point.within(mrow.geometry) or point.touches(mrow.geometry):
                    ward = mrow['Name']
                    break
            
            # Use municipality name as terminus name
            name_en = ward if ward != 'Unknown' else f'{lc}-Terminus'
            name_jp = ward  # placeholder
            
            new_stations.append({
                'station_id': f'{lc}T{1 if position == "start" else 2}',
                'name_en': name_en,
                'name_jp': name_jp,
                'line_code': lc,
                'sequence': 1 if position == 'start' else 2,
                'ward': ward,
                'geometry': point
            })
            print(f'  {lc} {position}: {name_en} ({ward})')
        continue
    
    first_st = line_st.iloc[0]
    last_st = line_st.iloc[-1]
    
    d_start = first_st.geometry.distance(line_start)
    d_end = last_st.geometry.distance(line_end)
    
    # Check start terminus
    if d_start > 0.005:  # more than ~500m
        # Find municipality
        ward = 'Unknown'
        for _, mrow in muni.iterrows():
            if line_start.within(mrow.geometry) or line_start.touches(mrow.geometry):
                ward = mrow['Name']
                break
        
        name_en = ward if ward != 'Unknown' else f'{lc}-Start'
        name_jp = ward
        
        new_stations.append({
            'station_id': f'{lc}T0',
            'name_en': name_en,
            'name_jp': name_jp,
            'line_code': lc,
            'sequence': 0,
            'ward': ward,
            'geometry': line_start
        })
        print(f'  {lc} START: {name_en} ({ward}) — {d_start*111000:.0f}m gap')
    
    # Check end terminus
    if d_end > 0.005:
        ward = 'Unknown'
        for _, mrow in muni.iterrows():
            if line_end.within(mrow.geometry) or line_end.touches(mrow.geometry):
                ward = mrow['Name']
                break
        
        name_en = ward if ward != 'Unknown' else f'{lc}-End'
        name_jp = ward
        
        max_seq = int(line_st['sequence'].max()) if len(line_st) > 0 else 0
        new_stations.append({
            'station_id': f'{lc}T{max_seq+1}',
            'name_en': name_en,
            'name_jp': name_jp,
            'line_code': lc,
            'sequence': max_seq + 1,
            'ward': ward,
            'geometry': line_end
        })
        print(f'  {lc} END: {name_en} ({ward}) — {d_end*111000:.0f}m gap')

print(f'\nAdded {len(new_stations)} terminus stations')

# Combine and fix sequences
if new_stations:
    new_gdf = gpd.GeoDataFrame(new_stations, crs='EPSG:4326')
    stations = pd.concat([stations, new_gdf], ignore_index=True)
    stations = gpd.GeoDataFrame(stations, crs='EPSG:4326')

# Fix sequences for all lines
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

print(f'Total stations: {len(stations)}')
stations.to_file(stations_path, driver='GPKG')
print(f'Saved')
