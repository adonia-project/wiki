import requests, json, sys, re
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
login_token = r.json()['query']['tokens']['logintoken']
r = S.post(API_URL, data={'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': login_token, 'format': 'json'})

# Load GIS data
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    gis = json.load(f)

# GIS line data
gis_lines = {}
for line_code, stations in gis['metro'].items():
    gis_lines[line_code] = {
        'count': len(stations),
        'first': stations[0]['name_en'].replace(f' ({line_code})', '').strip(),
        'last': stations[-1]['name_en'].replace(f' ({line_code})', '').strip(),
        'first_jp': stations[0].get('name_jp', ''),
        'last_jp': stations[-1].get('name_jp', ''),
    }

line_names = {
    'A': 'Asahi', 'B': 'Nanboku', 'C': 'Chuo', 'D': 'Tedorigawa',
    'G': 'Tokushige', 'H': 'Hitotsubashi', 'I': 'Imaichi',
    'K': 'Tokuyama', 'M': 'Miyoshi', 'N': 'Nagata',
    'P': 'Nankō Port Town', 'S': 'Shitayanagi', 'T': 'Tozai'
}

wiki_titles = {
    'A': 'Asahi Line', 'B': 'Nanboku Line (Okami)', 'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line', 'G': 'Tokushige Line', 'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line', 'K': 'Tokuyama Line', 'M': 'Miyoshi Line',
    'N': 'Nagata Line', 'P': 'Nankō Port Town Line', 'S': 'Shitayanagi Line',
    'T': 'Tozai Line (Okami)'
}

def pull_article(title):
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    return data['parse']['wikitext']['*'] if 'parse' in data else None

print("=" * 70)
print("GIS LINE DATA (AUTHORITATIVE)")
print("=" * 70)
for code in sorted(gis_lines.keys()):
    info = gis_lines[code]
    print(f"  {code}: {line_names.get(code, '?')} — {info['count']} stations, {info['first']} → {info['last']}")

# Pull Okami Metro main article
print("\n" + "=" * 70)
print("CHECKING OKAMI METRO MAIN ARTICLE")
print("=" * 70)
metro_article = pull_article('Okami Metro')
if metro_article:
    # Extract line table rows
    # Look for patterns like | A || Asahi || 21 || ...
    table_rows = re.findall(r'\|\s*([A-Z])\s*\|\|\s*(.*?)\s*\|\|\s*(\d+)\s*\|\|\s*(.*?)\s*\|\|', metro_article)
    print(f"\n  Found {len(table_rows)} line table rows")

    for code, name, count, terminals in table_rows:
        code = code.strip()
        name = name.strip()
        count = int(count.strip())

        gis_info = gis_lines.get(code)
        if not gis_info:
            print(f"\n  {code}: {name} — NOT IN GIS!")
            continue

        issues = []
        if count != gis_info['count']:
            issues.append(f"station count: wiki={count}, gis={gis_info['count']}")
        if name != line_names.get(code, ''):
            issues.append(f"name: wiki='{name}', expected='{line_names.get(code)}'")

        if issues:
            print(f"\n  {code} {name}: ISSUES: {'; '.join(issues)}")
        else:
            print(f"  {code} {name}: OK ({count} stations)")

# Check each individual article
print("\n" + "=" * 70)
print("CHECKING INDIVIDUAL LINE ARTICLES")
print("=" * 70)

for code in sorted(gis_lines.keys()):
    title = wiki_titles.get(code)
    if not title:
        continue

    content = pull_article(title)
    if not content:
        print(f"\n  {code} {line_names[code]}: ARTICLE NOT FOUND ('{title}')")
        continue

    gis_info = gis_lines[code]
    issues = []

    # Check station count in infobox
    stations_match = re.search(r'\|\s*stations\s*=\s*(\d+)', content)
    if stations_match:
        wiki_count = int(stations_match.group(1))
        if wiki_count != gis_info['count']:
            issues.append(f"infobox stations: wiki={wiki_count}, gis={gis_info['count']}")
    else:
        issues.append("infobox: no stations field found")

    # Check termini
    start_match = re.search(r'\|\s*start\s*=\s*(.*?)(?=\n\||\n\})', content)
    end_match = re.search(r'\|\s*end\s*=\s*(.*?)(?=\n\||\n\})', content)
    if start_match:
        wiki_start = start_match.group(1).strip().strip('[]').replace('Station|', '').strip()
        if wiki_start and gis_info['first'] not in wiki_start and wiki_start not in gis_info['first']:
            issues.append(f"start: wiki='{wiki_start}', gis='{gis_info['first']}'")
    if end_match:
        wiki_end = end_match.group(1).strip().strip('[]').replace('Station|', '').strip()
        if wiki_end and gis_info['last'] not in wiki_end and wiki_end not in gis_info['last']:
            issues.append(f"end: wiki='{wiki_end}', gis='{gis_info['last']}'")

    # Count station table rows
    # Count rows that have OMSN or station code pattern
    station_rows = re.findall(r'\|\s*' + code + r'\d{2}\s*\|\|', content)
    if not station_rows:
        # Try alternative pattern
        station_rows = re.findall(r'\{\{OMSN\|' + code + r'\|\d{2}\}\}', content)
    if station_rows:
        table_count = len(station_rows)
        if table_count != gis_info['count']:
            issues.append(f"table rows: wiki={table_count}, gis={gis_info['count']}")
    else:
        issues.append("could not count table rows (no OMSN pattern found)")

    # Check infobox template
    if '{{Infobox Public transit' in content:
        issues.append("uses Infobox Public transit (should be Infobox rail line)")
    if '{{Infobox rail line' not in content and '{{Infobox Public transit' not in content:
        issues.append("no infobox template found")

    # Check for color
    color_match = re.search(r'\|\s*color\s*=\s*#?([0-9a-fA-F]{6})', content)

    # Check for Ward vs Location
    if '!! Ward !!' in content or '! Ward !!' in content:
        issues.append("still uses 'Ward' instead of 'Location'")

    # Check for (LETTER) tags in station names
    tag_pattern = re.findall(r'\|\|\s+' + code + r'\d{2}\s+(.*?)\s*\([A-Z]\)\s*\|\|', content)
    if tag_pattern:
        issues.append(f"{len(tag_pattern)} station names still have ({code}) tags")

    if issues:
        print(f"\n  {code} {line_names[code]} ('{title}'):")
        for issue in issues:
            print(f"    - {issue}")
    else:
        print(f"  {code} {line_names[code]}: OK")

# Also check OR and Private lines in GIS
print("\n" + "=" * 70)
print("OR LINES IN GIS")
print("=" * 70)
for line_name, line_data in sorted(gis['or'].items()):
    code = line_data.get('code', 'N/A')
    count = len(line_data['stations'])
    first = line_data['stations'][0]['name_en'] if line_data['stations'] else 'N/A'
    last = line_data['stations'][-1]['name_en'] if line_data['stations'] else 'N/A'
    print(f"  {code}: {line_name} — {count} stations, {first} → {last}")

print("\n" + "=" * 70)
print("PRIVATE LINES IN GIS")
print("=" * 70)
for line_name, line_data in sorted(gis['private'].items()):
    code = line_data.get('code', 'N/A')
    count = len(line_data['stations'])
    first = line_data['stations'][0]['name_en'] if line_data['stations'] else 'N/A'
    last = line_data['stations'][-1]['name_en'] if line_data['stations'] else 'N/A'
    print(f"  {code}: {line_name} — {count} stations, {first} → {last}")
