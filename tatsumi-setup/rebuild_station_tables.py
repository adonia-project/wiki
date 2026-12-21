import geopandas as gpd
import re, os, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

# Read GeoPackage
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
stations = gpd.read_file(stations_path)
lines_gdf = gpd.read_file(lines_path, layer='Pkami Metro')

# Build lookup: (line_code, name_en) → sequence
station_seq = {}
# Build lookup: ward → list of (line_code, seq, name_en) for finding interchanges
all_stations = []

for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    name = str(row.get('name_en', '')).strip()
    jp = str(row.get('name_jp', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row.get('sequence', 0))
    geom = row.geometry
    
    station_seq[(lc, name)] = seq
    all_stations.append({
        'line_code': lc, 'name_en': name, 'name_jp': jp,
        'ward': ward, 'seq': seq, 'geometry': geom
    })

def find_interchanges(station_row, this_line_code):
    """Find all interchange stations within 300m in the same ward."""
    interchanges = []
    for other in all_stations:
        if other['line_code'] == this_line_code:
            continue
        if other['ward'] != station_row['ward']:
            continue
        dist = other['geometry'].distance(station_row['geometry']) * 111000
        if dist <= 300:
            interchanges.append(other)
    return interchanges

def build_station_table(line_code):
    """Build a complete station table for a line."""
    line_stations = sorted(
        [s for s in all_stations if s['line_code'] == line_code],
        key=lambda x: x['seq']
    )
    
    table = '{| class="wikitable sortable" style="margin:auto; text-align:center;"\n'
    table += '! # !! Station !! Sanese !! Ward !! Interchange\n'
    
    for st in line_stations:
        seq_str = f"{line_code}{st['seq']:02d}"
        
        # Find interchanges
        interchanges = find_interchanges(st, line_code)
        
        if interchanges:
            ich_parts = []
            for ich in interchanges:
                ich_seq = f"{ich['line_code']}{ich['seq']:02d}"
                ich_parts.append(f"{{{{OMSN|{ich['line_code']}|{ich['seq']:02d}}}}} [[{ich['name_en']}]]")
            ich_str = '<br>'.join(ich_parts)
        else:
            ich_str = ''
        
        table += f"|-\n| {seq_str} || {st['name_en']} || {st['name_jp']} || {st['ward']} || {ich_str}\n"
    
    table += '|}\n'
    return table

# Process each article
articles_dir = r'B:\02_GIT CONNECTED\wiki\articles'
line_files = {
    'Miyoshi Line.mediawiki': 'M',
    'Tozai Line (Okami).mediawiki': 'T',
    'Asahi Line.mediawiki': 'A',
    'Chūō Line (Okami).mediawiki': 'C',
    'Nanboku Line (Okami).mediawiki': 'B',
    'Tokuyama Line (Okami Metro).mediawiki': 'K',
    'Nagata Line.mediawiki': 'N',
    'Imaichi Line.mediawiki': 'I',
    'Shitayanagi Line.mediawiki': 'S',
    'Tedorigawa Line.mediawiki': 'D',
    'Hitotsubashi Line.mediawiki': 'H',
    'Tokushige Line.mediawiki': 'G',
    'Nankō Port Town Line.mediawiki': 'P',
}

for filename, line_code in line_files.items():
    filepath = os.path.join(articles_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Build the new station table
    new_table = build_station_table(line_code)
    
    # Find the station table in the article
    # The table starts with {| class="wikitable" and ends with |}
    # We need to find the station table specifically
    
    # Try different section headers
    section_patterns = [
        r'==\s*Station list\s*==.*?(?=\n==|\Z)',
        r'==\s*Stations\s*==.*?(?=\n==|\Z)',
    ]
    
    # Find the wikitable in the content
    # Look for the first {| class="wikitable" after a station-related heading
    station_section_start = -1
    for pattern in section_patterns:
        match = re.search(pattern, content, re.DOTALL)
        if match:
            station_section_start = match.start()
            station_section_end = match.end()
            break
    
    if station_section_start == -1:
        # Try to find by looking for the heading
        for heading in ['== Station list ==', '== Stations ==', '==Station list==', '==Stations==']:
            idx = content.find(heading)
            if idx != -1:
                station_section_start = idx
                # Find the next == heading after this one
                next_heading = content.find('\n==', idx + len(heading))
                if next_heading == -1:
                    station_section_end = len(content)
                else:
                    station_section_end = next_heading
                break
    
    if station_section_start != -1:
        # Find the wikitable within the station section
        section = content[station_section_start:station_section_end]
        table_start = section.find('{| class="wikitable')
        if table_start != -1:
            # Find the matching |}
            # Count {| and |} to find the end
            brace_count = 0
            i = table_start
            while i < len(section):
                if section[i:i+2] == '{|':
                    brace_count += 1
                    i += 2
                elif section[i:i+2] == '|}':
                    brace_count -= 1
                    if brace_count == 0:
                        table_end = i + 2
                        break
                    i += 2
                else:
                    i += 1
            
            # Replace the table
            old_table = section[table_start:table_end]
            new_section = section[:table_start] + new_table.strip() + section[table_end:]
            content = content[:station_section_start] + new_section + content[station_section_end:]
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  {line_code}: Rebuilt station table with {len([s for s in all_stations if s['line_code'] == line_code])} stations")
        else:
            print(f"  {line_code}: WARNING - No wikitable found in station section")
    else:
        print(f"  {line_code}: WARNING - No station section found")

print("\nDone!")
