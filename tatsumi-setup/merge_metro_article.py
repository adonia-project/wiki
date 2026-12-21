import geopandas as gpd
import sys
import statistics
from shapely.geometry import LineString
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

# Line metadata — mapping our line codes to the wiki article's line info
# Old article: M=1, Z=2(Tozai), A=3, C=4, B=5, K=6, N=7, I=8, S=9, T=10(Tedorigawa), H=11, G=12, P=NewTram
# Our data: T=Tozai(2), D=Tedorigawa(10)
line_order = [
    ('M', 'Miyoshi Line', '三好線', 'M', 1, 'Lavender', '#9370DB', 'white', 1935, '8 cars'),
    ('T', 'Tozai Line', '東西線', 'T', 2, 'Orange', '#f4a460', 'white', 1961, '6 cars'),
    ('A', 'Asahi Line', '朝日線', 'A', 3, 'Lime Green', '#32cd32', 'white', 1965, '8 cars'),
    ('C', 'Chūō Line', '中央線', 'C', 4, 'Green', '#009e60', 'white', 1967, '5 cars'),
    ('B', 'Nanboku Line', '南北線', 'B', 5, 'Blue', '#4169E1', 'white', 1969, '10 cars'),
    ('K', 'Tokuyama Line', '徳山線', 'K', 6, 'Purple', '#910f91', 'white', 1969, '10 cars'),
    ('N', 'Nagata Line', '長田線', 'N', 7, 'Pink', '#ff0099', 'white', 1990, '8 cars'),
    ('I', 'Imaichi Line', '今市線', 'I', 8, 'Light Brown', '#d46f09', 'white', 2006, '5 cars'),
    ('S', 'Shitayanagi Line', '下柳線', 'S', 9, 'Gold', '#ffd700', 'black', 1974, '6 cars'),
    ('D', 'Tedorigawa Line', '手取川線', 'D', 10, 'Dark Brown', '#663300', 'white', 1981, '6 cars'),
    ('H', 'Hitotsubashi Line', '一橋線', 'H', 11, 'Crimson', '#dc143c', 'white', 1988, '8 cars'),
    ('G', 'Tokushige Line', '徳重線', 'G', 12, 'Teal', '#008080', 'white', 1995, '10 cars'),
    ('P', 'Nankō Port Town Line', '南港ポートタウン線', 'P', 'New Tram', 'Light Blue', '#71a7d8', 'white', 1981, '4 cars (AGT)'),
]

# Calculate lengths and gather data
line_data = {}
total_stations = 0
total_length = 0

for lc, name, jp, code, num, color, hexcolor, textcolor, opened, train in line_order:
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
    
    line_data[lc] = {
        'name': name, 'jp': jp, 'code': code, 'num': num, 'color': color,
        'hexcolor': hexcolor, 'textcolor': textcolor, 'opened': opened, 'train': train,
        'length_km': length_km, 'stations': len(line_st),
        'first': str(line_st.iloc[0].get('name_en', '')).strip(),
        'last': str(line_st.iloc[-1].get('name_en', '')).strip(),
    }
    
    total_stations += len(line_st)
    total_length += length_km

total_length_mi = total_length * 0.621371

# Read the old article
old_path = r'B:\02_GIT CONNECTED\wiki\articles\Okami Metro OLD.mediawiki'
with open(old_path, 'r', encoding='utf-8') as f:
    old = f.read()

# Build the new article by editing the old one
article = old

# 1. Update infobox: stations and system_length
article = article.replace('| stations = 148<ref name="overview" />', f'| stations = {total_stations}<ref name="overview" />')
article = article.replace('| system_length = {{cvt|168.4|km|mi|abbr=on}}<ref name="overview"/><br>{{cvt|176|km|mi|abbr=on}} (incl. People Mover)', 
                          f'| system_length = {{{{cvt|{total_length:.1f}|km|mi|abbr=on}}}}<ref name="overview"/>')

# 2. Update intro paragraph: "13 main subway lines" and "4.98 million"
article = article.replace('operating 13 main subway lines and one automated guideway transit line', 
                          f'operating 12 main subway lines and one automated guideway transit line')
article = article.replace('The system spans {{convert|168.4|km|mi|sp=us}} of track and serves 148 stations.',
                          f'The system spans approximately {total_length:.1f} kilometers of track and serves {total_stations} stations.')

# 3. Update "Universal accessibility is a standard across all 148 stations"
article = article.replace('Universal accessibility is a standard across all 148 stations.',
                          f'Universal accessibility is a standard across all {total_stations} stations.')

# 4. Replace the line table
# Find the start and end of the line table
table_start = article.index('{| class="wikitable sortable" style="margin:auto; text-align:center;"')
table_end = article.index('|}') + 2
# Find the next |} after the AGT section
# Actually, let's find the closing |} of the table
search_start = table_start
brace_count = 0
i = table_start
while i < len(article):
    if article[i:i+2] == '{|':
        brace_count += 1
        i += 2
    elif article[i:i+2] == '|}':
        brace_count -= 1
        if brace_count == 0:
            table_end = i + 2
            break
        i += 2
    else:
        i += 1

new_table = '{| class="wikitable sortable" style="margin:auto; text-align:center;"\n|-\n! Name\n! Line color\n! Line icon\n! Line number\n! Sanese\n! First Opened\n! Length\n! Stations\n! Train Length\n|-\n|\n! colspan="9" | [[Rapid transit]]\n'

for lc, name, jp, code, num, color, hexcolor, textcolor, opened, train in line_order:
    if lc == 'P':
        new_table += '|-\n|\n! colspan="9" | [[Automated guideway transit]]\n'
    
    d = line_data[lc]
    line_link = f'[[{name}]]'
    if name == 'Tozai Line':
        line_link = '[[Tozai Line (Okami)|Tozai Line]]'
    elif name == 'Chūō Line':
        line_link = '[[Chūō Line (Okami)|Chūō Line]]'
    elif name == 'Nanboku Line':
        line_link = '[[Nanboku Line (Okami)|Nanboku Line]]'
    elif name == 'Tokuyama Line':
        line_link = '[[Tokuyama Line (Okami Metro)|Tokuyama Line]]'
    
    num_display = 'New Tram' if lc == 'P' else f'Line {num}'
    length_str = f'{{{{convert|{d["length_km"]:.1f}|km|mi|abbr=on}}}}'
    
    new_table += f'|-\n| style="text-align:left;" |{line_link}\n'
    new_table += f'| style="background:{hexcolor}; color:{textcolor};" | {color}\n'
    new_table += f'| style="text-align:center;"|{{{{OMSN|{code}|00}}}}\n'
    new_table += f'| {num_display}\n'
    new_table += f'| {jp}\n'
    new_table += f'| {opened}\n'
    new_table += f'| {length_str}\n'
    new_table += f'| {d["stations"]}\n'
    new_table += f'| {train}\n'

new_table += '|}'

article = article[:table_start] + new_table + article[table_end:]

# 5. Add station lists after the Stations section
# Find the "==See also==" section and insert station lists before it
see_also_pos = article.index('==See also==')

station_lists = '\n==Station list==\n\n'

for lc, name, jp, code, num, color, hexcolor, textcolor, opened, train in line_order:
    d = line_data[lc]
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    
    line_link = f'[[{name}|{name}]]'
    if name == 'Tozai Line':
        line_link = '[[Tozai Line (Okami)|Tozai Line]]'
    elif name == 'Chūō Line':
        line_link = '[[Chūō Line (Okami)|Chūō Line]]'
    elif name == 'Nanboku Line':
        line_link = '[[Nanboku Line (Okami)|Nanboku Line]]'
    elif name == 'Tokuyama Line':
        line_link = '[[Tokuyama Line (Okami Metro)|Tokuyama Line]]'
    
    station_lists += f'==={name}===\n\n'
    station_lists += f"''{jp}'', {('New Tram' if lc == 'P' else 'Line ' + str(num))}. {d['stations']} stations, {d['length_km']:.1f} km. Opened {opened}. {train}.\n\n"
    station_lists += '{| class="wikitable"\n! # !! Station !! Sanese !! Ward !! Interchange\n'
    
    for _, row in line_st.iterrows():
        seq = int(row['sequence'])
        sname = str(row.get('name_en', '')).strip()
        sjp = str(row.get('name_jp', '')).strip()
        ward = str(row.get('ward', '')).strip()
        
        # Find interchanges
        interchanges = []
        for _, other in stations.iterrows():
            other_lc = str(other.get('line_code', '')).strip()
            if other_lc == lc or not other_lc or other_lc in ('None', 'nan'):
                continue
            other_ward = str(other.get('ward', '')).strip()
            dist = other.geometry.distance(row.geometry) * 111000
            if dist <= 300 and other_ward == ward:
                other_name = str(other.get('name_en', '')).strip()
                interchanges.append(f'[[{other_name}]] ({other_lc})')
        
        interchange_str = '<br>'.join(interchanges) if interchanges else ''
        station_lists += f"|-\n| {seq} || {sname} || {sjp} || {ward} || {interchange_str}\n"
    
    station_lists += "|}\n\n"

article = article[:see_also_pos] + station_lists + article[see_also_pos:]

# Write
output_path = r'B:\02_GIT CONNECTED\wiki\articles\Okami Metro.mediawiki'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(article)

print(f"Article written: {len(article)} characters")
print(f"Total stations: {total_stations}")
print(f"Total length: {total_length:.1f} km ({total_length_mi:.1f} mi)")
print(f"Saved to: {output_path}")
