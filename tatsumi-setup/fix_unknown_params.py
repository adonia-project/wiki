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

# Map of parameter renames:
# logosize → logo_width
# terminals → REMOVE (already have start/end)
# track gauge → gauge
# el → electrification
# length → linelength

wiki_titles = {
    'A': 'Asahi Line', 'B': 'Nanboku Line (Okami)', 'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line', 'G': 'Tokushige Line', 'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line', 'K': 'Tokuyama Line', 'M': 'Miyoshi Line',
    'N': 'Nagata Line', 'P': 'Nankō Port Town Line', 'S': 'Shitayanagi Line',
    'T': 'Tozai Line (Okami)'
}

for code, title in sorted(wiki_titles.items()):
    content = pull_article(title)
    if not content:
        continue

    # Extract infobox
    infobox_match = re.search(r'(\{\{Infobox rail line\n.*?\n\}\})', content, re.DOTALL)
    if not infobox_match:
        continue

    infobox = infobox_match.group(0)
    original_infobox = infobox

    # 1. logosize → logo_width
    infobox = re.sub(r'\|\s*logosize\s*=', '| logo_width =', infobox)

    # 2. terminals → remove the line entirely (start/end already cover this)
    infobox = re.sub(r'\|\s*terminals\s*=\s*[^\n]*\n', '', infobox)

    # 3. track gauge → gauge
    infobox = re.sub(r'\|\s*track gauge\s*=', '| gauge =', infobox)

    # 4. el → electrification
    infobox = re.sub(r'\|\s*el\s*=', '| electrification =', infobox)

    # 5. length → linelength
    infobox = re.sub(r'\|\s*length\s*=', '| linelength =', infobox)

    if infobox != original_infobox:
        new_content = content[:infobox_match.start()] + infobox + content[infobox_match.end():]
        print(f"\n  {code} {title}:")
        push_article(title, new_content, 'Fix infobox parameters: logosize→logo_width, terminals removed, track gauge→gauge, el→electrification, length→linelength')
        time.sleep(3)
    else:
        print(f"  {code} {title}: no changes needed")
