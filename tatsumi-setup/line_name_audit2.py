import geopandas as gpd
import sys, os, re
sys.stdout.reconfigure(encoding='utf-8')

# Read station data to check line-level info
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(stations_path)

# Line data
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
lines = gpd.read_file(lines_path, layer='Pkami Metro')

# Wiki article names
wiki_titles = {
    'M': 'Miyoshi Line',
    'T': 'Tozai Line (Okami)',
    'A': 'Asahi Line',
    'C': 'Chūō Line (Okami)',
    'B': 'Nanboku Line (Okami)',
    'K': 'Tokuyama Line (Okami Metro)',
    'N': 'Nagata Line',
    'I': 'Imaichi Line',
    'S': 'Shitayanagi Line',
    'D': 'Tedorigawa Line',
    'H': 'Hitotsubashi Line',
    'G': 'Tokushige Line',
    'P': 'Nankō Port Town Line',
}

# Known Japanese names for each line (from the wiki articles)
wiki_kanji = {
    'M': '三好線',
    'T': '東西線',
    'A': '旭線',
    'C': '中央線',
    'B': '南北線',
    'K': '徳山線',
    'N': '永田線',
    'I': '今市線',
    'S': '下柳線',
    'D': '手取川線',
    'H': '一橋線',
    'G': '徳重線',
    'P': '南港ポートタウン線',
}

# Check each line
print("=== LINE NAME AUDIT ===\n")
print(f"{'Code':4s} {'GIS Name':25s} {'Wiki Title':30s} {'Kanji':20s} {'Match?'}")
print("-" * 100)

issues = []

for _, row in lines.iterrows():
    lc = str(row.get('letter code', '')).strip()
    gis_name = str(row.get('Name', '')).strip()
    wiki_name = wiki_titles.get(lc, '???')
    kanji = wiki_kanji.get(lc, '???')
    
    # Check if GIS name matches wiki name (ignoring disambiguation)
    gis_base = gis_name.replace(' Line', '').strip()
    wiki_base = re.sub(r'\s*\(.*\)', '', wiki_name).replace(' Line', '').strip()
    
    name_match = (gis_base.lower() == wiki_base.lower())
    
    status = 'OK' if name_match else 'MISMATCH'
    if not name_match:
        issues.append((lc, gis_name, wiki_name, kanji, f'Name mismatch: GIS={gis_base} vs Wiki={wiki_base}'))
    
    print(f"{lc:4s} {gis_name:25s} {wiki_name:30s} {kanji:20s} {status}")

# Now check the kanji against the English names
# The kanji should be the Japanese reading of the line name
print("\n=== KANJI MEANING CHECK ===\n")

# Known kanji readings for verification
kanji_readings = {
    'M': ('三好線', 'Miyoshi-sen', '三好 = Miyoshi, 線 = line'),
    'T': ('東西線', 'Tozai-sen', '東西 = East-West, 線 = line'),
    'A': ('旭線', 'Asahi-sen', '旭 = Asahi (morning sun), 線 = line'),
    'C': ('中央線', 'Chūō-sen', '中央 = Chūō (center), 線 = line'),
    'B': ('南北線', 'Nanboku-sen', '南北 = North-South, 線 = line'),
    'K': ('徳山線', 'Tokuyama-sen', '徳山 = Tokuyama, 線 = line'),
    'N': ('永田線', 'Nagata-sen', '永田 = Nagata, 線 = line'),
    'I': ('今市線', 'Imaichi-sen', '今市 = Imaichi, 線 = line'),
    'S': ('下柳線', 'Shitayanagi-sen', '下柳 = Shitayanagi (lower willow), 線 = line'),
    'D': ('手取川線', 'Tedorigawa-sen', '手取川 = Tedorigawa (river), 線 = line'),
    'H': ('一橋線', 'Hitotsubashi-sen', '一橋 = Hitotsubashi (one bridge), 線 = line'),
    'G': ('徳重線', 'Tokushige-sen', '徳重 = Tokushige, 線 = line'),
    'P': ('南港ポートタウン線', 'Nankō Pōto Taun-sen', '南港 = Nankō (south port), ポートタウン = Port Town, 線 = line'),
}

for lc in ['M', 'T', 'A', 'C', 'B', 'K', 'N', 'I', 'S', 'D', 'H', 'G', 'P']:
    kanji, reading, meaning = kanji_readings[lc]
    gis_name = ''
    for _, row in lines.iterrows():
        if str(row.get('letter code', '')).strip() == lc:
            gis_name = str(row.get('Name', '')).strip()
            break
    print(f"  {lc}: {gis_name:25s} -> {kanji:20s} ({reading}, {meaning})")

# Check for consistent kanji usage - does the kanji appear in station names?
# e.g., Miyoshi Line should have stations with 三好 in the name
print("\n=== LINE NAME KANJI IN STATION NAMES ===\n")

for lc in ['M', 'T', 'A', 'C', 'B', 'K', 'N', 'I', 'S', 'D', 'H', 'G', 'P']:
    kanji_base = wiki_kanji[lc].replace('線', '')
    line_stations = stations[stations['line_code'] == lc]
    matching = []
    for _, row in line_stations.iterrows():
        jp = str(row.get('name_jp', '')).strip()
        if kanji_base in jp:
            matching.append((str(row.get('name_en', '')).strip(), jp))
    
    if matching:
        print(f"  {lc} ({kanji_base}): Found in {len(matching)} stations: {matching[:3]}")
    else:
        print(f"  {lc} ({kanji_base}): NOT found in any station name")

# Check speed limits and gauge consistency
print("\n=== TECHNICAL DATA CHECK ===\n")
for _, row in lines.iterrows():
    lc = str(row.get('letter code', '')).strip()
    name = str(row.get('Name', '')).strip()
    speed = str(row.get('speed_limit', '')).strip()
    gauge = str(row.get('gauge', '')).strip()
    voltage = str(row.get('voltage', '')).strip()
    length = str(row.get('length_km', '')).strip()
    
    # Check for issues
    issue = ''
    if gauge == '1435':
        gauge_str = 'Standard (1435mm)'
    elif gauge == '1067':
        gauge_str = 'Narrow (1067mm)'
    elif gauge == 'AGT':
        gauge_str = 'AGT (people mover)'
    else:
        gauge_str = f'Unknown ({gauge})'
        issue = 'UNKNOWN GAUGE'
    
    if speed == '55' and gauge != 'AGT':
        issue = 'LOW SPEED FOR NON-AGT'
    
    if voltage == '750 V DC' and gauge != 'AGT':
        issue = 'UNUSUAL VOLTAGE'
    
    print(f"  {lc} {name:25s}  speed={speed}km/h  gauge={gauge_str}  voltage={voltage}  length={float(length):.1f}km  {issue}")

# Check line_id ordering
print("\n=== LINE ID ORDER ===\n")
for _, row in lines.sort_values('line_id').iterrows():
    lc = str(row.get('letter code', '')).strip()
    lid = str(row.get('line_id', '')).strip()
    name = str(row.get('Name', '')).strip()
    print(f"  line_id={lid}  code={lc}  name={name}")

# Check if Chuo should be Chūō (macron)
print("\n=== MACRON CHECK ===\n")
for _, row in lines.iterrows():
    lc = str(row.get('letter code', '')).strip()
    name = str(row.get('Name', '')).strip()
    wiki = wiki_titles.get(lc, '')
    
    if 'Chuo' in name and 'Chūō' in wiki:
        print(f"  C: GIS has 'Chuo' but wiki has 'Chūō' — macron missing in GIS")
    if 'Nanko' in name and 'Nankō' in wiki:
        print(f"  P: GIS has 'Nanko' but wiki has 'Nankō' — macron missing in GIS")

if not issues:
    print("\n=== NO ISSUES FOUND ===")
else:
    print(f"\n=== ISSUES ({len(issues)}) ===")
    for lc, gis, wiki, kanji, issue in issues:
        print(f"  {lc}: {issue}")
