import geopandas as gpd
import sys
import statistics
from shapely.geometry import LineString
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

# Line metadata
line_meta = {
    'M': ('Miyoshi Line', '三好線', 'M', 1, 'Lavender', 1935, '8 cars'),
    'T': ('Tozai Line', '東西線', 'T', 2, 'Orange', 1961, '6 cars'),
    'A': ('Asahi Line', '朝日線', 'A', 3, 'Lime Green', 1965, '8 cars'),
    'C': ('Chūō Line', '中央線', 'C', 4, 'Green', 1967, '5 cars'),
    'B': ('Nanboku Line', '南北線', 'B', 5, 'Blue', 1969, '10 cars'),
    'K': ('Tokuyama Line', '徳山線', 'K', 6, 'Purple', 1969, '10 cars'),
    'N': ('Nagata Line', '長田線', 'N', 7, 'Pink', 1990, '8 cars'),
    'I': ('Imaichi Line', '今市線', 'I', 8, 'Light Brown', 2006, '5 cars'),
    'S': ('Shitayanagi Line', '下柳線', 'S', 9, 'Gold', 1974, '6 cars'),
    'D': ('Tedorigawa Line', '手取川線', 'D', 10, 'Dark Brown', 1981, '6 cars'),
    'H': ('Hitotsubashi Line', '一橋線', 'H', 11, 'Crimson', 1988, '8 cars'),
    'G': ('Tokushige Line', '徳重線', 'G', 12, 'Teal', 1995, '10 cars'),
    'P': ('Nankō Port Town Line', '南港ポートタウン線', 'P', 'New Tram', 'Light Blue', 1981, '4 cars (AGT)'),
}

# Order by line number
line_order = ['M', 'T', 'A', 'C', 'B', 'K', 'N', 'I', 'S', 'D', 'H', 'G', 'P']

# Calculate lengths and gather data
line_data = {}
total_stations = 0
total_length = 0

for lc in line_order:
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    name, jp, code, num, color, opened, train = line_meta[lc]
    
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
    
    min_sp = min(spacings) if spacings else 0
    max_sp = max(spacings) if spacings else 0
    avg_sp = statistics.mean(spacings) if spacings else 0
    
    # Hub count
    hub_count = sum(1 for _, row in line_st.iterrows() if f'({lc})' in str(row.get('name_en', '')).strip())
    
    first = str(line_st.iloc[0].get('name_en', '')).strip()
    last = str(line_st.iloc[-1].get('name_en', '')).strip()
    
    line_data[lc] = {
        'name': name, 'jp': jp, 'code': code, 'num': num, 'color': color,
        'opened': opened, 'train': train, 'length_km': length_km,
        'stations': len(line_st), 'hubs': hub_count,
        'first': first, 'last': last,
        'min_sp': min_sp, 'max_sp': max_sp, 'avg_sp': avg_sp
    }
    
    total_stations += len(line_st)
    total_length += length_km

# Build the wiki article
article = f"""The '''Okami Metro''' (岡見メトロ, ''Okami Metoro'') is a major rapid transit system in the Okami Metropolitan Area of [[Okaiken]], operated by Okami Metro Co., Ltd., and originally opened in 1935 as the Okami Municipal Subway.

Okami Metro forms an integral part of the extensive mass transit system of [[Greater Okami]], operating 12 main subway lines and one automated guideway transit line. As of 2026, the network spans approximately {total_length:.1f} kilometers and serves {total_stations} stations, functioning as the primary urban transport backbone for Okami and connecting it to surrounding municipalities through its connections with many private rail operators in the area.

Okami Metro is legally classified partially under the Tram Act and partially under the Railway Business Act, though it operates entirely as a heavy rail metro system. Major routes include the [[Miyoshi Line]], which serves as the primary north-south artery beneath Miyoshi Boulevard, and the [[Tozai Line]], which bisects the city east-to-west. The system is closely integrated with regional rail networks, including [[Okaiken Railways]] (OR) and private railways such as [[Okami Electric Railway]] (Okaden), allowing for seamless through-service on several lines.

Following the privatization of the Okami Municipal Transportation Bureau on April 1, 2018, the system has undergone significant modernization, including the introduction of the Satori-AI integrated passenger management system and the rollout of new, modern rolling stock.

==History==

In 1905, the Okami Municipal Transportation Bureau began operating its municipal tram system. As the Imperial capital's industry expanded rapidly following the Sanese-Relastovan War, the streetcar network grew to cover most of the city. However, by the 1920s, surface congestion necessitated a grade-separated solution.

Construction of the first subway line began in 1930. The first section of what is now the Miyoshi Line opened in June 1935, operating between Okami Chūō and Hozumi Oiwake. It was the first publicly operated subway in the Mitoyagi Empire. Construction to connect the Miyoshi Line to the densely inhabited island of Tamashima was halted during the Great Adonian War but resumed aggressively in the 1960s to support the city's post-war economic miracle.

By 1970, a grid of six lines had been established. In the 1990s and 2000s, newer lines utilizing linear motor technology were introduced to serve the denser, older districts of the city where deep-bore tunneling was required.

On April 1, 2018, the system was privatized as Okami Metro Co., Ltd., ending over 80 years of direct municipal management.

==Lines==

Currently, there are 12 subway lines and one automated guideway transit (AGT) line known as the "New Tram." The system spans approximately {total_length:.1f} kilometers and serves {total_stations} stations.

A key feature of the Okami Metro is its extensive through-service agreements. The Tozai Line, for example, connects directly with the Okaiken Railways commuter lines, allowing passengers to travel from the western suburbs to the eastern industrial zones without changing trains. Other lines that offer through connection include the Nanboku Line with the Akitetsu Railway and the Okaiken Railways, and the Tokuyama Line with the Okaiken Railways and the Nankai Line.

{{| class="wikitable sortable"
! Name !! Line color !! Line icon !! Line number !! Sanese !! First Opened !! Length !! Stations !! Train Length
|-
! colspan="9" | Rapid transit
|-"""

for lc in line_order:
    d = line_data[lc]
    if lc == 'P':
        article += f'\n! colspan="9" | Automated guideway transit\n|-'
    
    length_mi = d['length_km'] * 0.621371
    num_display = 'New Tram' if lc == 'P' else 'Line ' + str(d['num'])
    article += f"""
| [[{d['name']}]] || {d['color']} || {d['code']} {d['num']} || {num_display} || {d['jp']} || {d['opened']} || {d['length_km']:.1f} km ({length_mi:.1f} mi) || {d['stations']} || {d['train']}
|-"""

article += """
|}

==Rolling stock==

Okami Metro operates a diverse fleet of rolling stock tailored to the specific technical requirements of its lines. The majority of the network utilizes standard third-rail electrification (750 V DC). However, the Kita Line, Nagata Line, and Imaichi Line utilize overhead catenary systems (1,500 V DC) to facilitate through-service with suburban commuter rail lines and to accommodate linear motor propulsion.

The newest addition to the fleet is the 4000 Series, introduced in 2023 on the Miyoshi Line and Chūō Line. These trains feature a futuristic design reminiscent of a spacecraft, with hexagonal windows and onboard Wi-Fi integrated with the city's Satori Network. They were specifically commissioned to serve as the face of the transport network for the upcoming Expo.

{| class="wikitable"
! Series !! Note
|-
| 2000 series || Mainstay of the Miyoshi and Tozai Lines. Refurbished in 2018.
|-
| 30000 series || Operated on the Miyoshi, Asahi, and Nanboku Lines.
|-
| 70 series || Linear motor train operated on the Nagata Line.
|-
| 4000 series || Newest flagship fleet. Entered service June 2023 on Chūō and Miyoshi Lines.
|}

==Stations==

Okami Metro stations are renowned for their integration with the city's environment. Following the 2018 privatization, major hubs like Okami Central Station and Miyoshi-Oike were renovated to include massive LED displays and biometric ticketing gates.

Universal accessibility is a standard across all stations. The "One Route" initiative ensures that there is at least one barrier-free path from street level to the platform at every station in the network.

"""

# Add station list per line
article += "==Station list==\n\n"

for lc in line_order:
    d = line_data[lc]
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    
    article += f"==={d['name']}===\n\n"
    article += f"'''{d['jp']}''', Line {d['num']}, {d['color']}. {d['stations']} stations, {d['length_km']:.1f} km. Opened {d['opened']}. {d['train']}.\n\n"
    article += '{| class="wikitable"\n! # !! Station !! Sanese !! Ward !! Interchange\n'
    
    for _, row in line_st.iterrows():
        seq = int(row['sequence'])
        name = str(row.get('name_en', '')).strip()
        jp = str(row.get('name_jp', '')).strip()
        ward = str(row.get('ward', '')).strip()
        
        # Find interchanges
        interchanges = []
        for _, other in stations.iterrows():
            other_lc = str(other.get('line_code', '')).strip()
            if other_lc == lc or not other_lc or other_lc in ('None', 'nan'):
                continue
            other_ward = str(other.get('ward', '')).strip()
            d2 = other.geometry.distance(row.geometry) * 111000
            if d2 <= 300 and other_ward == ward:
                other_name = str(other.get('name_en', '')).strip()
                other_jp = str(other.get('name_jp', '')).strip()
                interchanges.append(f"[[{other_name}]] ({other_lc})")
        
        interchange_str = '<br>'.join(interchanges) if interchanges else ''
        article += f"|-\n| {seq} || {name} || {jp} || {ward} || {interchange_str}\n"
    
    article += "|}\n\n"

article += """==See also==

* [[Transport in Okaiken]]
* [[List of Okami Metro stations]]
* [[Okaiken National Railways]]

{{Metro systems in Okaiken}}

[[Category:Okaiken railways]]
[[Category:Rapid transit in Okaiken]]
[[Category:Okami Metro| ]]
"""

# Write to file
output_path = r'B:\02_GIT CONNECTED\wiki\articles\Okami Metro.mediawiki'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(article)

print(f"Article written to: {output_path}")
print(f"Length: {len(article)} characters")
print(f"Total stations: {total_stations}")
print(f"Total length: {total_length:.1f} km")
