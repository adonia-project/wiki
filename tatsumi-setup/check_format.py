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

titles = [
    'Miyoshi Line', 'Nanboku Line (Okami)', 'Asahi Line', 'Chūō Line (Okami)',
    'Tedorigawa Line', 'Tokushige Line', 'Hitotsubashi Line', 'Imaichi Line',
    'Tokuyama Line', 'Nagata Line', 'Nankō Port Town Line', 'Shitayanagi Line', 'Tozai Line (Okami)'
]

for title in titles:
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    if 'parse' not in data:
        print(f"\n{'='*60}\nNOT FOUND: {title}\n{'='*60}")
        continue
    content = data['parse']['wikitext']['*']

    # Extract infobox
    infobox_match = re.search(r'\{\{Infobox rail line.*?\n\}\}', content, re.DOTALL)
    infobox = infobox_match.group(0) if infobox_match else "NO INFOBOX FOUND"

    # Extract table header (first wikitable)
    table_match = re.search(r'\{\| class="wikitable.*?\n(?:\|.*?\n)*?\n', content)
    # Find the header row
    header_match = re.search(r'\{\| class="wikitable[^"]*"[^>]*>(.*?)(?=\n\|-\n)', content, re.DOTALL)

    # Find all table headers
    table_headers = re.findall(r'!\s*(.*?)\s*!!', content)

    print(f"\n{'='*60}")
    print(f"ARTICLE: {title}")
    print(f"{'='*60}")

    # Check infobox fields
    print("\n--- INFOBOX ---")
    # Extract key fields
    for field in ['logo', 'logosize', 'name', 'color', 'type', 'system', 'stations', 'start', 'end', 'terminals', 'stock', 'length', 'el', 'track gauge', 'speed']:
        match = re.search(rf'\|\s*{re.escape(field)}\s*=\s*(.*?)(?=\n\||\n\}})', infobox)
        if match:
            val = match.group(1).strip()
            if len(val) > 80:
                val = val[:80] + '...'
            print(f"  {field}: {val}")

    # Check if OMSN is in the name field
    if '{{OMSN' in infobox:
        omsn_match = re.search(r'\|\s*name\s*=\s*(.*?)(?=\n\||\n\}})', infobox)
        if omsn_match and '{{OMSN' in omsn_match.group(1):
            print(f"  WARNING: name field still has OMSN template!")

    # Check table header
    print("\n--- TABLE HEADERS ---")
    # Find all unique table header patterns
    headers = re.findall(r'\{\| class="wikitable[^"]*"[^>]*>\n(!.*?\n)', content)
    for i, h in enumerate(headers):
        print(f"  Table {i+1}: {h.strip()}")

    # Check if "Ward" still appears in headers
    if '! Ward !!' in content or '!! Ward !!' in content or '! Ward\n' in content:
        print("  WARNING: 'Ward' still in table header!")

    # Check if "Location" is in headers
    if 'Location' in content and '!! Location' in content:
        print("  OK: Location column found")
    elif 'Location' not in content:
        print("  WARNING: No Location column found")

    # Check if coordinates exist
    if '{{coord' in content.lower() or 'coordinates' in content.lower():
        print("  WARNING: Coordinates found in article")

    # Check if (LETTER) tags are in station names
    # Look for patterns like "Station (X)" in table rows
    tag_matches = re.findall(r'\|\| [^|]+\([A-Z]\) \|\|', content)
    if tag_matches:
        print(f"  WARNING: Found {len(tag_matches)} station names with (LETTER) tags: {tag_matches[:3]}")

    # Check Location format - should have "-ku, Okami"
    loc_matches = re.findall(r'\|\| ([^|]+-ku, Okami) \|\|', content)
    loc_no_ku = re.findall(r'\|\| ([^|]+, Okami) \|\|', content)
    loc_no_ku = [l for l in loc_no_ku if '-ku' not in l]
    if loc_no_ku:
        print(f"  WARNING: Found {len(loc_no_ku)} locations without -ku: {loc_no_ku[:3]}")
    elif loc_matches:
        print(f"  OK: {len(loc_matches)} locations with -ku format")

    # Short summary
    print(f"\n  Article length: {len(content)} chars")
