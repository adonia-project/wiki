import requests, json, sys, re, time
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

# Login
r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
login_token = r.json()['query']['tokens']['logintoken']
r = S.post(API_URL, data={'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': login_token, 'format': 'json'})
print(f"Login: {r.json().get('login', {}).get('result')}")

# Get edit token
r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
edit_token = r.json()['query']['tokens']['csrftoken']

def pull_article(title):
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    if 'parse' in data:
        return data['parse']['wikitext']['*']
    return None

def push_article(title, text, summary):
    r = S.post(API_URL, data={'action': 'edit', 'title': title, 'text': text,
        'token': edit_token, 'summary': summary, 'format': 'json', 'bot': '1'})
    result = r.json()
    if 'edit' in result and result['edit']['result'] == 'Success':
        print(f"  Pushed '{title}' — revid {result['edit'].get('newrevid', '?')}")
        return True
    else:
        print(f"  FAILED '{title}': {result}")
        return False

# Fix 1: Miyoshi Line — add -ku to ward names in Location column
print("=== Fixing Miyoshi Line ===")
content = pull_article('Miyoshi Line')
if content:
    # Replace patterns like "Yuyama, Okami" → "Yuyama-ku, Okami" but NOT "Okami Chuo, Okami" type patterns
    # The Location column has entries like "| Yuyama || " or "| Aoi || "
    # We need to find all Location entries and add -ku

    # Known wards from the GIS data for M line
    wards = ['Yuyama', 'Sugisawa', 'Iwaida', 'Kanda', 'Tatara', 'Sakura', 'Nishi', 'Aoi',
             'Chiyoda', 'Chuo', 'Tama', 'Tamade', 'Rokumanji', 'Minato', 'Tobe', 'Masaki',
             'Nagata', 'Kawaramachi', 'Nakayama', 'Hojo', 'Komatsushima', 'Shigenobu',
             'Kawauchi', 'Mitsu-Minato', 'Karasaki', 'Kita', 'Nishi-Minato']

    for ward in wards:
        # Match "| Ward || " (table cell) but not "Ward-ku" (already fixed)
        content = content.replace(f'| {ward} || ', f'| {ward}-ku || ')
        # Also match "| Ward\n" at end of line
        content = re.sub(rf'\| {ward}(?=\s*\n)', f'| {ward}-ku', content)

    # But we need to be careful — some entries might already have -ku or might be "Okami" (city level)
    # Let's also handle the case where it's already "Ward, Okami" without -ku
    # Actually, the original format was just "Ward" in the Ward column, and the agents changed it to "Ward, Okami"
    # So we need to change "Ward, Okami" → "Ward-ku, Okami"

    # Re-read and do a cleaner approach
    content = pull_article('Miyoshi Line')
    # Replace "Ward, Okami" patterns — but only for known wards, not for "Okami" itself
    for ward in wards:
        content = content.replace(f'{ward}, Okami', f'{ward}-ku, Okami')
        # Also handle standalone ward in cell
        content = content.replace(f'| {ward} ||', f'| {ward}-ku ||')

    push_article('Miyoshi Line', content, 'Fix Location column: add -ku suffix to ward names')
    time.sleep(3)

# Fix 2: Nanboku Line — same fix
print("=== Fixing Nanboku Line ===")
content = pull_article('Nanboku Line (Okami)')
if content:
    wards_b = ['Kume', 'Oka', 'Nagata', 'Chiyoda', 'Chuo', 'Minato', 'Tama', 'Nakayama',
               'Hojo', 'Komatsushima', 'Shigenobu', 'Kawauchi', 'Mitsu-Minato', 'Karasaki',
               'Kita', 'Nishi-Minato', 'Sugamo', 'Tobe', 'Masaki', 'Rokumanji', 'Yuyama',
               'Aoi', 'Nishi', 'Kanda', 'Sakura', 'Iwaida', 'Tatara', 'Minami',
               'Kawaramachi', 'Tamade']

    for ward in wards_b:
        content = content.replace(f'{ward}, Okami', f'{ward}-ku, Okami')
        content = content.replace(f'| {ward} ||', f'| {ward}-ku ||')

    push_article('Nanboku Line (Okami)', content, 'Fix Location column: add -ku suffix to ward names')
    time.sleep(3)

# Fix 3: Asahi Line — same fix
print("=== Fixing Asahi Line ===")
content = pull_article('Asahi Line')
if content:
    wards_a = ['Aoi', 'Chiyoda', 'Chuo', 'Tama', 'Tamade', 'Rokumanji', 'Minato', 'Tobe',
               'Masaki', 'Nagata', 'Kawaramachi', 'Nakayama', 'Hojo', 'Komatsushima',
               'Shigenobu', 'Kawauchi', 'Mitsu-Minato', 'Karasaki', 'Kita', 'Nishi-Minato',
               'Sugamo', 'Nishi', 'Kanda', 'Sakura', 'Iwaida', 'Tatara', 'Minami',
               'Yuyama', 'Kume', 'Oka']

    for ward in wards_a:
        content = content.replace(f'{ward}, Okami', f'{ward}-ku, Okami')
        content = content.replace(f'| {ward} ||', f'| {ward}-ku ||')

    push_article('Asahi Line', content, 'Fix Location column: add -ku suffix to ward names')
    time.sleep(3)

# Fix 4: Tokushige Line — fix rolling stock Type B → Type A
print("=== Fixing Tokushige Line rolling stock ===")
content = pull_article('Tokushige Line')
if content:
    # Fix rolling stock references
    content = content.replace('Type B', 'Type A')
    content = content.replace('8-car', '10-car')
    content = content.replace('8 cars', '10 cars')
    # Also fix the infobox stock field if it mentions specific series
    push_article('Tokushige Line', content, 'Fix rolling stock: Type B (8-car) → Type A (10-car)')

print("\n=== All fixes done ===")
