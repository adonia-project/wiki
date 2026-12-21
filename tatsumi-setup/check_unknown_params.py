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
print(f"Login: {r.json().get('login', {}).get('result')}")

# Get pages in the category
r = S.get(API_URL, params={
    'action': 'query',
    'list': 'categorymembers',
    'cmtitle': 'Category:Pages using infobox rail line with unknown parameters',
    'cmlimit': '50',
    'format': 'json'
})
data = r.json()
pages = data.get('query', {}).get('categorymembers', [])
print(f"Found {len(pages)} pages in category:\n")
for p in pages:
    print(f"  {p['title']}")

# For each page, pull the infobox and check for unknown parameters
print("\n=== CHECKING INFOBOXES FOR UNKNOWN PARAMETERS ===\n")

# First, let's check what parameters the Infobox rail line template actually supports
# by pulling the template documentation
r = S.get(API_URL, params={'action': 'parse', 'page': 'Template:Infobox rail line', 'prop': 'wikitext', 'format': 'json'}, timeout=30)
template_data = r.json()
if 'parse' in template_data:
    template_text = template_data['parse']['wikitext']['*']
    # Find all parameter names in the template
    # Look for {{{parameter_name|...}}} patterns
    template_params = set(re.findall(r'\{\{\{([^|}]+)', template_text))
    print(f"Template supports these parameters:")
    for p in sorted(template_params):
        print(f"  {p.strip()}")
else:
    print("Could not fetch template")

# Now check each article
wiki_titles = {
    'A': 'Asahi Line', 'B': 'Nanboku Line (Okami)', 'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line', 'G': 'Tokushige Line', 'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line', 'K': 'Tokuyama Line', 'M': 'Miyoshi Line',
    'N': 'Nagata Line', 'P': 'Nankō Port Town Line', 'S': 'Shitayanagi Line',
    'T': 'Tozai Line (Okami)'
}

for code, title in sorted(wiki_titles.items()):
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    if 'parse' not in data:
        continue
    content = data['parse']['wikitext']['*']

    infobox_match = re.search(r'\{\{Infobox rail line\n(.*?)\n\}\}', content, re.DOTALL)
    if not infobox_match:
        continue

    infobox_content = infobox_match.group(1)
    # Extract all parameter names used
    used_params = re.findall(r'\|\s*([^=]+?)\s*=', infobox_content)
    used_params = [p.strip() for p in used_params]

    # Check which are unknown
    if template_params:
        unknown = [p for p in used_params if p.strip() not in template_params]
        if unknown:
            print(f"\n  {code} {title}: UNKNOWN PARAMS: {unknown}")
