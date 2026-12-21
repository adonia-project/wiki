import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'})

# Login
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
token = r.json()['query']['tokens']['logintoken']
r = session.post(api_url, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': token, 'format': 'json'
})
print(f"Logged in: {r.json()['login']['result']}")

# Get CSRF token
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrf = r.json()['query']['tokens']['csrftoken']

# Pull current main article
r = session.get(api_url, params={
    'action': 'parse', 'page': 'Okami Metro', 'prop': 'wikitext', 'format': 'json'
})
wikitext = r.json()['parse']['wikitext']['*']

# Find and remove the station list section
# It starts with "==Station list==" and ends before "==See also=="
station_list_start = wikitext.find('==Station list==')
see_also_start = wikitext.find('==See also==')

if station_list_start != -1 and see_also_start != -1:
    # Remove the station list section
    wikitext = wikitext[:station_list_start] + wikitext[see_also_start:]
    print("Removed station list section from main article")

# Add Shinkansen connection info to the Lines section
# Find the line about through-service
through_service_text = """A key feature of the Okami Metro is its extensive through-service agreements. The [[Tozai Line (Okami)|Tozai Line]], for example, connects directly with the [[Okaiken Railways]] commuter lines, allowing passengers to travel from the western suburbs to the eastern industrial zones without changing trains. Other lines that offer through connection include the [[Nanboku Line (Okami)|Nanboku Line]] with the [[Akitetsu|Akitetsu Railway]] and the Okaiken Railways, and the [[Tokuyama Line (Okami Metro)|Tokuyama Line]] with the Okaiken Railways and the [[Nankai Main Line|Nankai Line]]."""

shinkansen_addition = """

=== Connections to Okaiken Railways ===

The Okami Metro connects with the [[Okaiken Railways]] (OR) mainline and Shinkansen network at three major interchange stations:

* '''[[Okami Chuo Station|Okami Chūō]]''' (Miyoshi, Chūō, Shitayanagi lines) — the primary rail hub of Okami, serving the OR Main Line and the OR Shinkansen. All three metro lines converge at this station, making it the busiest interchange in the network.
* '''Imaichi-Meimon''' (Shitayanagi Line) — a provisional OR mainline stop on the eastern approaches to central Okami, providing regional rail connections to the Imaichi district.
* '''[[Minami Okami Station|Minami Okami]]''' (Tozai, Tokushige lines) — the southern gateway to the OR network, with provisional Shinkansen services planned for the southern corridor. This station serves as a major park-and-ride facility for commuters from the southern suburbs.

These connections form the backbone of Greater Okami's integrated regional rail network, allowing seamless transfer between the metro system and intercity rail services."""

# Find the through-service paragraph and add after it
if through_service_text in wikitext:
    wikitext = wikitext.replace(through_service_text, through_service_text + shinkansen_addition)
    print("Added Shinkansen/OR connection section")
else:
    print("WARNING: Could not find through-service paragraph")

# Save
output_path = r'B:\02_GIT CONNECTED\wiki\articles\Okami Metro.mediawiki'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(wikitext)
print(f"Saved: {len(wikitext)} characters")

# Now create redirects
redirects = [
    ('Tozai Line', '#REDIRECT [[Tozai Line (Okami)]]'),
    ('Chuo Line (Okami)', '#REDIRECT [[Chūō Line (Okami)]]'),
    ('Chūō Line', '#REDIRECT [[Chūō Line (Okami)]]'),
    ('Nanboku Line', '#REDIRECT [[Nanboku Line (Okami)]]'),
    ('Tokuyama Line', '#REDIRECT [[Tokuyama Line (Okami Metro)]]'),
    ('Hitotsubashi Line', '#REDIRECT [[Hitotsubashi Line]]'),
    ('Tedorigawa Line', '#REDIRECT [[Tedorigawa Line]]'),
    ('Tokushige Line', '#REDIRECT [[Tokushige Line]]'),
    ('Miyoshi Line', '#REDIRECT [[Miyoshi Line]]'),
    ('Asahi Line', '#REDIRECT [[Asahi Line]]'),
    ('Nagata Line', '#REDIRECT [[Nagata Line]]'),
    ('Imaichi Line', '#REDIRECT [[Imaichi Line]]'),
    ('Shitayanagi Line', '#REDIRECT [[Shitayanagi Line]]'),
    ('Nanko Port Town Line', '#REDIRECT [[Nankō Port Town Line]]'),
    ('Nankō Port Town Line', '#REDIRECT [[Nankō Port Town Line]]'),
    ('Okami Chuo Station', '#REDIRECT [[Okami Chuo]]'),
    ('Minami Okami Station', '#REDIRECT [[Minami Okami]]'),
]

print(f"\n=== CREATING REDIRECTS ===")
for title, content in redirects:
    r = session.post(api_url, data={
        'action': 'edit', 'title': title, 'text': content,
        'summary': 'Redirect created via Takeru (Letta Code auto-sync)',
        'token': csrf, 'format': 'json', 'bot': 'true',
        'createonly': 'true'  # Only create if page doesn't exist
    })
    result = r.json()
    if 'error' in result:
        if 'articleexist' in str(result['error'].get('code', '')):
            print(f"  SKIP: '{title}' already exists")
        else:
            print(f"  ERROR: '{title}': {result['error'].get('info', 'unknown')}")
    else:
        rev_id = result['edit'].get('newrevid', '?')
        print(f"  Created redirect: '{title}' (rev {rev_id})")

# Push the updated main article
print(f"\n=== PUSHING UPDATED MAIN ARTICLE ===")
with open(output_path, 'r', encoding='utf-8') as f:
    content = f.read()
r = session.post(api_url, data={
    'action': 'edit', 'title': 'Okami Metro', 'text': content,
    'summary': 'Removed station lists (moved to line articles), added Shinkansen/OR connection section',
    'token': csrf, 'format': 'json', 'bot': 'true'
})
result = r.json()
if 'error' in result:
    print(f"ERROR: {result['error']}")
else:
    rev_id = result['edit'].get('newrevid', '?')
    print(f"Pushed 'Okami Metro' (rev {rev_id})")
