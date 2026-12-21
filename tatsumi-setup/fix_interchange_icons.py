import geopandas as gpd
import re, os, sys
sys.stdout.reconfigure(encoding='utf-8')

# Read GeoPackage
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(stations_path)

# Build lookup: (line_code, name_en) → sequence number
# Also build: name_en → list of (line_code, sequence)
station_lookup = {}
name_to_lines = {}

for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    name = str(row.get('name_en', '')).strip()
    seq = int(row.get('sequence', 0))
    
    station_lookup[(lc, name)] = seq
    
    # Also store by base name (without line suffix)
    base_name = re.sub(r'\s*\([A-Z]\)\s*$', '', name).strip()
    if base_name not in name_to_lines:
        name_to_lines[base_name] = []
    name_to_lines[base_name].append((lc, seq, name))

def format_interchange(line_code, station_name):
    """Format an interchange entry with OMSN line icon."""
    # Look up the sequence number for this station on this line
    # Try exact name match first
    seq = None
    if (line_code, station_name) in station_lookup:
        seq = station_lookup[(line_code, station_name)]
    else:
        # Try base name match
        base = re.sub(r'\s*\([A-Z]\)\s*$', '', station_name).strip()
        if base in name_to_lines:
            for lc2, s2, n2 in name_to_lines[base]:
                if lc2 == line_code:
                    seq = s2
                    break
    
    if seq is not None:
        return f'{{{{OMSN|{line_code}|{seq:02d}}}}} [[{station_name}]]'
    else:
        return f'{{{{OMSN|{line_code}|00}}}} [[{station_name}]]'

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
    
    # Find and fix interchange entries in the station table
    # Pattern: [[Station Name (X)]] (X) or [[Station Name]] (X)
    # Also handle <br> separated multiple interchanges
    
    def replace_interchange(match):
        """Replace a single interchange entry with OMSN format."""
        station_name = match.group(1)
        line_code = match.group(2)
        return format_interchange(line_code, station_name)
    
    # Pattern: [[Station Name (X)]] (X) or [[Station Name]] (X)
    # Match: [[...]] (X) where X is a single letter
    pattern = r'\[\[([^\]]+)\]\]\s*\(([A-Z])\)'
    new_content = re.sub(pattern, replace_interchange, content)
    
    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  {line_code}: Updated interchanges with OMSN icons")
    else:
        print(f"  {line_code}: No changes needed (or pattern not found)")

# Now add SVG to main article
main_path = os.path.join(articles_dir, 'Okami Metro.mediawiki')
with open(main_path, 'r', encoding='utf-8') as f:
    main_content = f.read()

# Add the SVG map after the infobox (before the first text)
# Find the end of the infobox (first }})
# Actually, let's add it after the introduction, before the History section
# Or better: add it right after the infobox

# Find the line table section and add the map before it
lines_section = main_content.find('==Lines==')
if lines_section != -1:
    map_insert = f'[[File:Okami Metro Map.svg|thumb|right|400px|Okami Metro system map. All 13 lines and 412 stations.]]\n\n'
    if 'Okami Metro Map.svg' not in main_content:
        main_content = main_content[:lines_section] + map_insert + main_content[lines_section:]
        with open(main_path, 'w', encoding='utf-8') as f:
            f.write(main_content)
        print("\n  Added SVG map to main article")
    else:
        print("\n  SVG map already in main article")
else:
    print("\n  WARNING: Could not find ==Lines== section in main article")

print("\nDone!")
