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

def pull_article(title):
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    return data['parse']['wikitext']['*'] if 'parse' in data else None

# Check Tokushige rolling stock
print("=== TOKUSHIGE LINE — ROLLING STOCK ===")
content = pull_article('Tokushige Line')
if content:
    stock_match = re.search(r'\|\s*stock\s*=\s*(.*?)(?=\n\||\n\})', content)
    if stock_match:
        print(f"  stock: {stock_match.group(1).strip()}")
    # Check for Type A or Type B references
    if 'Type A' in content:
        print("  OK: Type A found")
    elif 'Type B' in content:
        print("  WARNING: Type B found (should be Type A)")
    # Check infobox length
    length_match = re.search(r'\|\s*length\s*=\s*(.*?)(?=\n\||\n\})', content)
    if length_match:
        print(f"  length: {length_match.group(1).strip()}")

# Check Tokuyama length discrepancy
print("\n=== TOKUYAMA LINE — LENGTH CHECK ===")
content = pull_article('Tokuyama Line')
if content:
    length_match = re.search(r'\|\s*length\s*=\s*(.*?)(?=\n\||\n\})', content)
    if length_match:
        print(f"  individual article length: {length_match.group(1).strip()}")

# Check main article length for K
metro = pull_article('Okami Metro')
if metro:
    # Find Tokuyama row in main table
    k_match = re.search(r'Tokuyama Line.*?Line 6.*?{{cvt\|(.*?)\|km', metro, re.DOTALL)
    if k_match:
        print(f"  main article length: {k_match.group(1)} km")

# Check all individual articles for rolling stock type consistency
print("\n=== ROLLING STOCK TYPE CHECK ===")
expected_types = {
    'A': 'Type B (8-car)', 'B': 'Type A (10-car)', 'C': 'Type D (5-car)',
    'D': 'Type C (6-car)', 'G': 'Type A (10-car)', 'H': 'Type B (8-car)',
    'I': 'Type D (5-car)', 'K': 'Type A (10-car)', 'M': 'Type B (8-car)',
    'N': 'Type B (8-car)', 'P': 'AGT (4-car)', 'S': 'Type C (6-car)',
    'T': 'Type C (6-car)'
}

wiki_titles = {
    'A': 'Asahi Line', 'B': 'Nanboku Line (Okami)', 'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line', 'G': 'Tokushige Line', 'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line', 'K': 'Tokuyama Line', 'M': 'Miyoshi Line',
    'N': 'Nagata Line', 'P': 'Nankō Port Town Line', 'S': 'Shitayanagi Line',
    'T': 'Tozai Line (Okami)'
}

for code, expected in expected_types.items():
    content = pull_article(wiki_titles[code])
    if not content:
        print(f"  {code}: ARTICLE NOT FOUND")
        continue

    # Check for the expected type
    expected_short = expected.split(' ')[0] + ' ' + expected.split(' ')[1]  # e.g. "Type A"
    expected_cars = expected.split('(')[1].split(')')[0]  # e.g. "10-car"

    found_type = None
    for t in ['Type A', 'Type B', 'Type C', 'Type D', 'AGT']:
        if t in content:
            found_type = t
            break

    if found_type and found_type in expected:
        print(f"  {code} {wiki_titles[code]}: OK ({found_type})")
    elif found_type:
        print(f"  {code} {wiki_titles[code]}: WRONG — found {found_type}, expected {expected}")
    else:
        # Check if it's just missing the type label
        print(f"  {code} {wiki_titles[code]}: no type label found (expected {expected})")

# Check main article for G line
print("\n=== MAIN ARTICLE G LINE CHECK ===")
if metro:
    g_match = re.search(r'Tokushige Line.*?Type\s+(\w+)\s*\((\d+-car|4-car)\)', metro, re.DOTALL)
    if g_match:
        print(f"  Main article G: Type {g_match.group(1)} ({g_match.group(2)})")
    else:
        # Try broader search
        g_section = re.search(r'Tokushige.*?Type.*?(?:car\))', metro, re.DOTALL)
        if g_section:
            print(f"  Found: {g_section.group(0)[:200]}")
        else:
            print("  Could not find G type in main article")
