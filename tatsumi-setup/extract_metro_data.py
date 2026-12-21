import geopandas as gpd
import json
import sys
import statistics
from shapely.geometry import LineString
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

line_order = [
    ('M', 'Miyoshi Line', '三好線', 1, 'Lavender', '#9370DB', 'white', 1935, '8 cars'),
    ('T', 'Tozai Line', '東西線', 2, 'Orange', '#f4a460', 'white', 1961, '6 cars'),
    ('A', 'Asahi Line', '朝日線', 3, 'Lime Green', '#32cd32', 'white', 1965, '8 cars'),
    ('C', 'Chūō Line', '中央線', 4, 'Green', '#009e60', 'white', 1967, '5 cars'),
    ('B', 'Nanboku Line', '南北線', 5, 'Blue', '#4169E1', 'white', 1969, '10 cars'),
    ('K', 'Tokuyama Line', '徳山線', 6, 'Purple', '#910f91', 'white', 1969, '10 cars'),
    ('N', 'Nagata Line', '長田線', 7, 'Pink', '#ff0099', 'white', 1990, '8 cars'),
    ('I', 'Imaichi Line', '今市線', 8, 'Light Brown', '#d46f09', 'white', 2006, '5 cars'),
    ('S', 'Shitayanagi Line', '下柳線', 9, 'Gold', '#ffd700', 'black', 1974, '6 cars'),
    ('D', 'Tedorigawa Line', '手取川線', 10, 'Dark Brown', '#663300', 'white', 1981, '6 cars'),
    ('H', 'Hitotsubashi Line', '一橋線', 11, 'Crimson', '#dc143c', 'white', 1988, '8 cars'),
    ('G', 'Tokushige Line', '徳重線', 12, 'Teal', '#008080', 'white', 1995, '10 cars'),
    ('P', 'Nankō Port Town Line', '南港ポートタウン線', 'New Tram', 'Light Blue', '#71a7d8', 'white', 1981, '4 cars (AGT)'),
]

# Train type classification
train_types = {
    'B': 'Type A', 'G': 'Type A', 'K': 'Type A',  # 10-car
    'A': 'Type B', 'H': 'Type B', 'M': 'Type B', 'N': 'Type B',  # 8-car
    'D': 'Type C', 'S': 'Type C', 'T': 'Type C',  # 6-car
    'C': 'Type D', 'I': 'Type D',  # 5-car
    'P': 'AGT',  # people mover
}

all_data = {}

for lc, name, jp, num, color, hexcolor, textcolor, opened, train in line_order:
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    
    # Calculate length
    line_geom = lines[lines['letter code'].astype(str).str.strip() == lc]
    if len(line_geom) > 0:
        geom = line_geom.iloc[0].geometry
        coords = list(geom.coords)
        length_m = 0
        for i in range(len(coords)-1):
            dx = (coords[i+1][0] - coords[i][0]) * 111000
            dy = (coords[i+1][1] - coords[i][1]) * 111000
            length_m += (dx**2 + dy**2)**0.5
        length_km = length_m / 1000
    else:
        length_km = 0
    
    # Spacing stats
    spacings = []
    coords_list = [(row.geometry.x, row.geometry.y) for _, row in line_st.iterrows()]
    for i in range(len(coords_list)-1):
        dx = (coords_list[i+1][0] - coords_list[i][0]) * 111000
        dy = (coords_list[i+1][1] - coords_list[i][1]) * 111000
        spacings.append((dx**2 + dy**2)**0.5)
    
    # Hub count
    hub_count = sum(1 for _, row in line_st.iterrows() if f'({lc})' in str(row.get('name_en', '')).strip())
    
    # Station list with interchanges
    station_list = []
    for _, row in line_st.iterrows():
        seq = int(row['sequence'])
        sname = str(row.get('name_en', '')).strip()
        sjp = str(row.get('name_jp', '')).strip()
        ward = str(row.get('ward', '')).strip()
        
        interchanges = []
        for _, other in stations.iterrows():
            other_lc = str(other.get('line_code', '')).strip()
            if other_lc == lc or not other_lc or other_lc in ('None', 'nan'):
                continue
            other_ward = str(other.get('ward', '')).strip()
            dist = other.geometry.distance(row.geometry) * 111000
            if dist <= 300 and other_ward == ward:
                other_name = str(other.get('name_en', '')).strip()
                interchanges.append({'line': other_lc, 'name': other_name, 'distance': round(dist)})
        
        station_list.append({
            'seq': seq, 'name_en': sname, 'name_jp': sjp, 'ward': ward,
            'lat': round(row.geometry.y, 5), 'lon': round(row.geometry.x, 5),
            'interchanges': interchanges
        })
    
    all_data[lc] = {
        'line_code': lc, 'name': name, 'name_jp': jp, 'line_number': num,
        'color': color, 'hex_color': hexcolor, 'text_color': textcolor,
        'opened': opened, 'train_length': train, 'train_type': train_types[lc],
        'stations': len(line_st), 'hubs': hub_count,
        'length_km': round(length_km, 1),
        'min_spacing': round(min(spacings), 0) if spacings else 0,
        'max_spacing': round(max(spacings), 0) if spacings else 0,
        'avg_spacing': round(statistics.mean(spacings), 0) if spacings else 0,
        'first_station': str(line_st.iloc[0].get('name_en', '')).strip(),
        'last_station': str(line_st.iloc[-1].get('name_en', '')).strip(),
        'station_list': station_list
    }

# Save to JSON
output = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\metro_data.json'
with open(output, 'w', encoding='utf-8') as f:
    json.dump(all_data, f, indent=2, ensure_ascii=False)

total_stations = sum(d['stations'] for d in all_data.values())
total_length = sum(d['length_km'] for d in all_data.values())

print(f"Data extracted: {len(all_data)} lines, {total_stations} stations, {total_length:.1f} km")
print(f"Saved to: {output}")

# Print summary for rolling stock design
print(f"\n=== ROLLING STOCK DESIGN ===")
for lc, name, jp, num, color, hexcolor, textcolor, opened, train in line_order:
    d = all_data[lc]
    print(f"  {lc} {name}: {d['train_type']}, {train}, {d['stations']} stations, {d['length_km']} km, opened {opened}")
