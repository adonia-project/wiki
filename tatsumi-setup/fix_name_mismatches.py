import requests, json, sys, re, time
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
print(f"Login: {r.json().get('login', {}).get('result')}")

r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
edit_token = r.json()['query']['tokens']['csrftoken']

def pull_article(title):
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    return data['parse']['wikitext']['*'] if 'parse' in data else None

def push_article(title, text, summary):
    r = S.post(API_URL, data={'action': 'edit', 'title': title, 'text': text,
        'token': edit_token, 'summary': summary, 'format': 'json', 'bot': '1'})
    result = r.json()
    if 'edit' in result and result['edit']['result'] == 'Success':
        print(f"  Pushed '{title}' — revid {result['edit'].get('newrevid', '?')}")
    else:
        print(f"  FAILED: {result}")

# Fix 1: Miyoshi Line — remove -ku from station NAMES (not locations)
print("=== Fixing Miyoshi Line station names (-ku accidentally added) ===")
content = pull_article('Miyoshi Line')
if content:
    # The -ku was added to station names in the Station column
    # Pattern: {{OMSN|M|05}} || Sakura-ku || 佐倉 || ...
    # Should be: {{OMSN|M|05}} || Sakura || 佐倉 || ...
    # But Location column should keep -ku: || Sakura-ku, Okami ||

    fixes = {
        'Sakura-ku': 'Sakura',
        'Iwaida-ku': 'Iwaida',
        'Tatara-ku': 'Tatara',
        'Rokumanji-ku': 'Rokumanji',
        'Masaki-ku': 'Masaki',
    }

    for old, new in fixes.items():
        # Only replace in the station name position (after OMSN, before kanji)
        # Pattern: || Sakura-ku ||  — this is the station name column
        # But NOT: || Sakura-ku, Okami || — this is the location column
        content = re.sub(
            rf'\|\| {old} \|\|',
            f'|| {new} ||',
            content
        )

    push_article('Miyoshi Line', content, 'Fix: remove -ku suffix accidentally added to station names')
    time.sleep(3)

# Fix 2: Hitotsubashi Line — fix station names
print("\n=== Fixing Hitotsubashi Line station names ===")
content = pull_article('Hitotsubashi Line')
if content:
    # S07: Byakudou-machi → Terao Tabata
    # S22: Byakudou-machi → Hiiragi-cho
    # S26: Nami → Yui-tani
    # Need to be careful — S07 and S22 both have "Byakudou-machi"
    # Use sequence numbers to disambiguate

    # S07: {{OMSN|H|07}} || Byakudou-machi → Terao Tabata
    content = re.sub(
        r'(\{\{OMSN\|H\|07\}\}\s*\|\|)\s*Byakudou-machi',
        r'\1Terao Tabata',
        content
    )
    # S22: {{OMSN|H|22}} || Byakudou-machi → Hiiragi-cho
    content = re.sub(
        r'(\{\{OMSN\|H\|22\}\}\s*\|\|)\s*Byakudou-machi',
        r'\1Hiiragi-cho',
        content
    )
    # S26: {{OMSN|H|26}} || Nami → Yui-tani
    content = re.sub(
        r'(\{\{OMSN\|H\|26\}\}\s*\|\|)\s*Nami',
        r'\1Yui-tani',
        content
    )

    push_article('Hitotsubashi Line', content, 'Fix station names to match GIS: S07 Terao Tabata, S22 Hiiragi-cho, S26 Yui-tani')
    time.sleep(3)

# Fix 3: Imaichi Line — fix station names
print("\n=== Fixing Imaichi Line station names ===")
content = pull_article('Imaichi Line')
if content:
    # S04: Mizu-cho → Mizumachi
    content = re.sub(
        r'(\{\{OMSN\|I\|04\}\}\s*\|\|)\s*Mizu-cho',
        r'\1Mizumachi',
        content
    )
    # S20: Mashita → Kachidoki
    content = re.sub(
        r'(\{\{OMSN\|I\|20\}\}\s*\|\|)\s*Mashita',
        r'\1Kachidoki',
        content
    )
    # S21: Kachidoki → Tatsumi
    content = re.sub(
        r'(\{\{OMSN\|I\|21\}\}\s*\|\|)\s*Kachidoki',
        r'\1Tatsumi',
        content
    )

    push_article('Imaichi Line', content, 'Fix station names to match GIS: S04 Mizumachi, S20 Kachidoki, S21 Tatsumi')
    time.sleep(3)

# Fix 4: Nagata Line — fix station name
print("\n=== Fixing Nagata Line station name ===")
content = pull_article('Nagata Line')
if content:
    # S27: Byakudou-cho → Tama-Byakudou
    content = re.sub(
        r'(\{\{OMSN\|N\|27\}\}\s*\|\|)\s*Byakudou-cho',
        r'\1Tama-Byakudou',
        content
    )
    push_article('Nagata Line', content, 'Fix station name to match GIS: N27 Tama-Byakudou')
    time.sleep(3)

# Fix 5: Shitayanagi Line — fix station names
print("\n=== Fixing Shitayanagi Line station names ===")
content = pull_article('Shitayanagi Line')
if content:
    # S20: Byakudou-cho → Tama-Byakudou
    content = re.sub(
        r'(\{\{OMSN\|S\|20\}\}\s*\|\|)\s*Byakudou-cho',
        r'\1Tama-Byakudou',
        content
    )
    # S29: Byakudou-machi → Terao Tabata
    content = re.sub(
        r'(\{\{OMSN\|S\|29\}\}\s*\|\|)\s*Byakudou-machi',
        r'\1Terao Tabata',
        content
    )
    push_article('Shitayanagi Line', content, 'Fix station names to match GIS: S20 Tama-Byakudou, S29 Terao Tabata')
    time.sleep(3)

print("\n=== All name fixes done ===")
print("TODO: Tokuyama Line (K) still needs table rebuilt — all 21 stations missing from wiki table")
