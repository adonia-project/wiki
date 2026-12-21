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

# Load GIS data for valid line names
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    gis = json.load(f)

# Build set of valid line names
valid_metro_lines = {'Miyoshi', 'Tozai', 'Chūō', 'Chuo', 'Asahi', 'Shitayanagi', 'Nagata',
    'Hitotsubashi', 'Nanboku', 'Imaichi', 'Tokuyama', 'Tedorigawa', 'Tokushige',
    'Nankō', 'Nanko', 'Port Town'}
valid_or_lines = set()
for name in gis['or'].keys():
    clean = name.replace('OR ', '')
    valid_or_lines.add(clean)
    valid_or_lines.add(name)
valid_priv_lines = set()
for name in gis['private'].keys():
    valid_priv_lines.add(name)

# All valid line names (for checking)
all_valid = valid_metro_lines | valid_or_lines | valid_priv_lines
all_valid |= {'Okami Metro', 'Okami', 'Okaiken', 'OR', 'Private'}

# Known wrong/fictional line names that might appear
wrong_lines = [
    'Kawaramachi Line', 'Kawanami Line', 'Nakayama Line', 'Yuyama Line',
    'Tama Line', 'Minato Line', 'Kita Line', 'Nishi Line',
    'Sakura Line', 'Aoi Line', 'Chiyoda Line', 'Minami Line',
    'Kawaramachi', 'Kawanami',
]

wiki_titles = {
    'A': 'Asahi Line', 'B': 'Nanboku Line (Okami)', 'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line', 'G': 'Tokushige Line', 'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line', 'K': 'Tokuyama Line', 'M': 'Miyoshi Line',
    'N': 'Nagata Line', 'P': 'Nankō Port Town Line', 'S': 'Shitayanagi Line',
    'T': 'Tozai Line (Okami)'
}

# ============================================================
# PART 1: Fix Tokuyama Line table format + K14 kanji
# ============================================================
print("=== Fixing Tokuyama Line table format ===")
content = pull_article('Tokuyama Line')
if content:
    # Fix K14 kanji: 裏町 → 由紀大学前
    content = content.replace('裏町', '由紀大学前')

    # The table uses | on separate lines. Convert to || format matching other articles.
    # Current format:
    # | {{OMSN|K|01}}
    # | [[Tokai Station|Tokai]]
    # | 遠海
    # |
    # | rowspan="2" | [[Nishi-ku, Okami]]
    #
    # Target format (matching other articles):
    # {{OMSN|K|01}} || Tokai || 遠海 || || Nishi-ku, Okami

    # Actually, let me just normalize the table. The multi-line format is valid wiki
    # but inconsistent with other articles. Let me rebuild the table from GIS data.

    # Load K line transfer data
    with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\k_line_subset.json', 'r', encoding='utf-8') as f:
        k_data = json.load(f)

    k_stations = k_data['stations']
    k_transfers = k_data['transfers']

    # Build new table
    # Header: # | Station | Sanese | Location | Interchange
    new_table = '{| class="wikitable" style="text-align:center; font-size:95%;"\n'
    new_table += '! style="border-bottom:3px solid #{{Okami Metro color|K}};" | #\n'
    new_table += '! style="border-bottom:3px solid #{{Okami Metro color|K}};" | Station\n'
    new_table += '! style="border-bottom:3px solid #{{Okami Metro color|K}};" | Sanese\n'
    new_table += '! style="border-bottom:3px solid #{{Okami Metro color|K}};" | Location\n'
    new_table += '! style="border-bottom:3px solid #{{Okami Metro color|K}};" | Interchange\n'

    for s in k_stations:
        seq = s['sequence']
        code = s['code']
        name = s['name_en']
        jp = s.get('name_jp', '')
        ward = s.get('ward', '')

        # Format location
        if ward:
            location = f"{ward}-ku, Okami"
        else:
            location = "—"

        # Format transfers
        transfers_str = k_transfers.get(str(seq), [])
        transfer_parts = []
        for t in transfers_str:
            if t['type'] == 'metro':
                display = t.get('display', t.get('wiki_title', ''))
                wiki_title = t.get('wiki_title', display)
                if display == wiki_title:
                    transfer_parts.append(f"{{{{OMSN|{t['code']}|{t['seq']:02d}}}}} [[{wiki_title}]]")
                else:
                    transfer_parts.append(f"{{{{OMSN|{t['code']}|{t['seq']:02d}}}}} [[{wiki_title}|{display}]]")
            elif t['type'] == 'or':
                transfer_parts.append(f"[[{t.get('wiki', '')}]]")
            elif t['type'] == 'private':
                transfer_parts.append(f"[[{t.get('wiki', '')}]]")
        transfers = '<br>'.join(transfer_parts) if transfer_parts else ''

        new_table += f"|-\n| {{{{OMSN|K|{seq:02d}}}}} || {name} || {jp} || {location} || {transfers}\n"

    new_table += '|}'

    # Replace the old table
    old_table_match = re.search(r'\{\| class="wikitable".*?\n\|\}', content, re.DOTALL)
    if old_table_match:
        content = content[:old_table_match.start()] + new_table + content[old_table_match.end():]
        push_article('Tokuyama Line', content, 'Fix: normalize table format to match other articles, fix K14 kanji')
    else:
        print("  Could not find old table to replace")
    time.sleep(3)

# ============================================================
# PART 2: Fix Miyoshi type in main article (Type A → Type B)
# ============================================================
print("\n=== Fixing Miyoshi type in main article ===")
content = pull_article('Okami Metro')
if content:
    # Find the Miyoshi row and fix Type A → Type B
    # The Miyoshi row should have Type B (8-car)
    # Find "Miyoshi Line" then the next Type reference
    miyoshi_idx = content.find('[[Miyoshi Line')
    if miyoshi_idx >= 0:
        # Find the next "Type X" after Miyoshi
        type_match = re.search(r'Type \w+ \(\d+-car\)', content[miyoshi_idx:miyoshi_idx+500])
        if type_match:
            old_type = type_match.group(0)
            if 'Type A' in old_type:
                new_type = old_type.replace('Type A', 'Type B').replace('10-car', '8-car')
                # Replace only in the Miyoshi row
                start = miyoshi_idx + type_match.start()
                end = miyoshi_idx + type_match.end()
                content = content[:start] + new_type + content[end:]
                push_article('Okami Metro', content, 'Fix Miyoshi Line rolling stock: Type A (10-car) → Type B (8-car)')
            elif 'Type B' in old_type:
                print("  Already correct (Type B)")
            else:
                print(f"  Unexpected type: {old_type}")
    time.sleep(3)

# ============================================================
# PART 3: Check all articles for wrong line names in prose text
# ============================================================
print("\n=== Checking articles for wrong/non-existent line names ===")

for code, title in sorted(wiki_titles.items()):
    content = pull_article(title)
    if not content:
        continue

    # Find all "X Line" mentions in the article text
    # Exclude the article's own line name and valid lines
    line_mentions = re.findall(r'(\w[\w-]* Line)', content)

    own_name = title.replace(' (Okami)', '').replace(' Line', '')

    found_wrong = []
    for mention in line_mentions:
        # Normalize
        mention_clean = mention.replace(' Line', '')

        # Skip if it's the article's own line
        if mention_clean == own_name or mention_clean == 'Line':
            continue

        # Check if this is a valid line name
        is_valid = False
        for valid in all_valid:
            if mention_clean.lower() == valid.lower() or mention_clean.lower().replace('ō','o') == valid.lower().replace('ō','o'):
                is_valid = True
                break

        # Also check partial matches (e.g., "Okami Tobu" vs "OR Okami-Tobu")
        if not is_valid:
            for valid in all_valid:
                if mention_clean.lower() in valid.lower() or valid.lower() in mention_clean.lower():
                    is_valid = True
                    break

        if not is_valid:
            found_wrong.append(mention)

    if found_wrong:
        # Deduplicate
        found_wrong = list(set(found_wrong))
        print(f"\n  {code} {title}:")
        for w in found_wrong:
            # Count occurrences and find context
            count = content.count(w)
            first_pos = content.find(w)
            context = content[max(0, first_pos-50):first_pos+len(w)+50]
            # Clean up context for display
            context = context.replace('\n', ' ').strip()
            print(f"    '{w}' ({count}x) — ...{context}...")
