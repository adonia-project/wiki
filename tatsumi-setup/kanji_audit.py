import geopandas as gpd
import re, sys, os
sys.stdout.reconfigure(encoding='utf-8')

# Read GeoPackage
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(stations_path)

# Also read the wiki articles to check what kanji is actually in the tables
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

# Collect all kanji from the wiki articles' station tables
wiki_kanji = {}  # (line_code, station_name) -> kanji from wiki
gpkg_kanji = {}  # (line_code, station_name) -> kanji from gpkg

# Read GeoPackage kanji
for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    name = str(row.get('name_en', '')).strip()
    jp = str(row.get('name_jp', '')).strip()
    gpkg_kanji[(lc, name)] = jp

# Read wiki article kanji
# Pattern in the table: | {{OMSN|X|NN}} || Station Name || Kanji || Ward || Interchange
# Or: | {{OMSN|X|NN}}\n| Station Name\n| Kanji\n| Ward\n| Interchange
for filename, lc in line_files.items():
    filepath = os.path.join(articles_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the station table
    table_start = content.find('{| class="wikitable')
    if table_start == -1:
        print(f"  {lc}: No wikitable found!")
        continue
    
    # Find table end
    brace_count = 0
    i = table_start
    while i < len(content):
        if content[i:i+2] == '{|':
            brace_count += 1
            i += 2
        elif content[i:i+2] == '|}':
            brace_count -= 1
            if brace_count == 0:
                table_end = i + 2
                break
            i += 2
        else:
            i += 1
    
    table = content[table_start:table_end]
    
    # Parse rows - could be single-line or multi-line format
    # Single-line: | {{OMSN|M|01}} || Yuyama Chuo || 友山中央 || Yuyama || 
    # Multi-line: | {{OMSN|M|01}}\n| Yuyama Chuo\n| 友山中央\n| Yuyama\n| 
    
    # Try single-line first
    rows = table.split('|-\n')[1:]  # Skip header
    
    for row in rows:
        # Single-line format
        if '||' in row:
            cols = row.split('||')
            if len(cols) >= 3:
                # Col 0: | {{OMSN|X|NN}}  -> extract station name
                col0 = cols[0].strip()
                # Extract station name from col 0 (after the OMSN template)
                # Col 1: Station name
                station_name = cols[1].strip()
                # Col 2: Kanji
                kanji = cols[2].strip()
                
                # Extract line code and seq from OMSN
                omsn_match = re.search(r'OMSN\|([A-Z])\|(\d{2})', col0)
                if omsn_match:
                    row_lc = omsn_match.group(1)
                    wiki_kanji[(row_lc, station_name)] = kanji
        else:
            # Multi-line format
            lines = row.strip().split('\n')
            if len(lines) >= 4:
                # Line 0: | {{OMSN|X|NN}}
                # Line 1: | Station Name
                # Line 2: | Kanji
                # Line 3: | Ward
                col0 = lines[0].strip()
                station_name = lines[1].strip().lstrip('| ').strip()
                kanji = lines[2].strip().lstrip('| ').strip()
                
                omsn_match = re.search(r'OMSN\|([A-Z])\|(\d{2})', col0)
                if omsn_match:
                    row_lc = omsn_match.group(1)
                    wiki_kanji[(row_lc, station_name)] = kanji

# Compare wiki kanji with GeoPackage kanji
print("=== KANJI AUDIT ===\n")
mismatches = []
missing_wiki = []
missing_gpkg = []
non_cjk = []

for (lc, name), wiki_jp in sorted(wiki_kanji.items()):
    gpkg_jp = gpkg_kanji.get((lc, name), '')
    
    # Check for non-CJK characters
    has_non_cjk = False
    for ch in wiki_jp:
        if not ('\u4e00' <= ch <= '\u9fff' or '\u3040' <= ch <= '\u30ff' or '\u3000' <= ch <= '\u303f' or ch in 'ー・'):
            has_non_cjk = True
            break
    
    if has_non_cjk:
        non_cjk.append((lc, name, wiki_jp))
    
    if gpkg_jp and wiki_jp and wiki_jp != gpkg_jp:
        mismatches.append((lc, name, wiki_jp, gpkg_jp))
    elif not gpkg_jp and wiki_jp:
        missing_gpkg.append((lc, name, wiki_jp))
    elif gpkg_jp and not wiki_jp:
        missing_wiki.append((lc, name, gpkg_jp))

# Check for suspicious kanji - kanji that don't match the station name
# This is harder to check programmatically, but we can flag stations where
# the wiki kanji seems off (e.g., contains romaji, numbers, or is empty)
print(f"Total wiki entries: {len(wiki_kanji)}")
print(f"Total GeoPackage entries: {len(gpkg_kanji)}")
print(f"Mismatches (wiki vs gpkg): {len(mismatches)}")
print(f"Missing in wiki: {len(missing_wiki)}")
print(f"Missing in gpkg: {len(missing_gpkg)}")
print(f"Non-CJK characters: {len(non_cjk)}")

if mismatches:
    print(f"\n--- MISMATCHES (wiki vs GeoPackage) ---")
    for lc, name, wiki_jp, gpkg_jp in mismatches:
        print(f"  {lc} {name}: wiki='{wiki_jp}' vs gpkg='{gpkg_jp}'")

if non_cjk:
    print(f"\n--- NON-CJK CHARACTERS ---")
    for lc, name, jp in non_cjk:
        print(f"  {lc} {name}: '{jp}'")

if missing_wiki:
    print(f"\n--- MISSING KANJI IN WIKI ---")
    for lc, name, jp in missing_wiki:
        print(f"  {lc} {name}: gpkg has '{jp}'")

if missing_gpkg:
    print(f"\n--- MISSING KANJI IN GPKG ---")
    for lc, name, jp in missing_gpkg:
        print(f"  {lc} {name}: wiki has '{jp}'")

# Also check for empty kanji
empty_kanji = [(lc, name) for (lc, name), jp in wiki_kanji.items() if not jp or jp == '—' or jp == '-']
if empty_kanji:
    print(f"\n--- EMPTY KANJI IN WIKI ---")
    for lc, name in empty_kanji:
        print(f"  {lc} {name}")

# Print all kanji for manual review
print(f"\n--- ALL KANJI BY LINE ---")
for lc in ['M', 'T', 'A', 'C', 'B', 'K', 'N', 'I', 'S', 'D', 'H', 'G', 'P']:
    line_entries = [(name, wiki_kanji.get((lc, name), '???')) for (lc2, name) in wiki_kanji if lc2 == lc]
    if line_entries:
        print(f"\n  Line {lc}:")
        for name, jp in line_entries:
            gpkg_jp = gpkg_kanji.get((lc, name), '')
            match = 'OK' if jp == gpkg_jp else f'DIFF (gpkg: {gpkg_jp})'
            print(f"    {name:30s} -> {jp:15s} {match}")
