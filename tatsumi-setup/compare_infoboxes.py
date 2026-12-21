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

# Pull Miyoshi Line as the reference template
print("=== MIYOSHI LINE (REFERENCE) ===")
miyoshi = pull_article('Miyoshi Line')
if miyoshi:
    infobox_match = re.search(r'\{\{Infobox rail line.*?\n\}\}', miyoshi, re.DOTALL)
    if infobox_match:
        print(infobox_match.group(0))

# Pull all other articles and show their infoboxes
wiki_titles = {
    'A': 'Asahi Line', 'B': 'Nanboku Line (Okami)', 'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line', 'G': 'Tokushige Line', 'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line', 'K': 'Tokuyama Line', 'N': 'Nagata Line',
    'P': 'Nankō Port Town Line', 'S': 'Shitayanagi Line', 'T': 'Tozai Line (Okami)'
}

for code, title in sorted(wiki_titles.items()):
    content = pull_article(title)
    if not content:
        print(f"\n{'='*60}\n{code} {title}: NOT FOUND\n{'='*60}")
        continue

    infobox_match = re.search(r'\{\{Infobox (?:rail line|Public transit).*?\n\}\}', content, re.DOTALL)
    if infobox_match:
        print(f"\n{'='*60}")
        print(f"{code} {title}")
        print(f"{'='*60}")
        print(infobox_match.group(0))
    else:
        print(f"\n{'='*60}\n{code} {title}: NO INFOBOX FOUND\n{'='*60}")
