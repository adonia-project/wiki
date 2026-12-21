"""Search wiki for Minamiise and get its coordinates."""
import requests, json, sys, re, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

# Search for Minamiise
resp = session.get(wiki_url, params={
    'action': 'query', 'list': 'search', 'srsearch': 'Minamiise',
    'srprop': 'snippet', 'format': 'json'
}, headers=headers)
data = resp.json()
if 'query' in data and 'search' in data['query']:
    for result in data['query']['search']:
        print(f"Search result: {result['title']}")

# Also try to get the Minamiise page directly
for title in ['Minamiise', 'Minamiise, Kagami', 'Minamiise District']:
    resp = session.get(wiki_url, params={
        'action': 'query', 'titles': title, 'prop': 'revisions',
        'rvprop': 'content', 'format': 'json'
    }, headers=headers)
    data = resp.json()
    pages = data['query']['pages']
    pid = list(pages.keys())[0]
    if pid != '-1' and 'revisions' in pages[pid]:
        content = pages[pid]['revisions'][0]['*']
        # Find coordinates
        coord = re.search(r'\|\s+coordinates\s*=\s*([^\n]+)', content)
        if coord:
            print(f"\n{title}: coordinates = {coord.group(1).strip()[:100]}")
        else:
            # Check for coord template anywhere
            coord2 = re.search(r'\{\{coord\|[^}]+\}\}', content)
            if coord2:
                print(f"\n{title}: found coord template: {coord2.group()[:100]}")
            else:
                print(f"\n{title}: page found but no coordinates")
    else:
        print(f"\n{title}: not found")

# Also check the List of municipalities page for Minamiise
resp = session.get(wiki_url, params={
    'action': 'query', 'titles': 'List of municipalities in Okaiken', 'prop': 'revisions',
    'rvprop': 'content', 'format': 'json'
}, headers=headers)
data = resp.json()
pages = data['query']['pages']
pid = list(pages.keys())[0]
if 'revisions' in pages[pid]:
    content = pages[pid]['revisions'][0]['*']
    # Find Minamiise
    for line in content.split('\n'):
        if 'Minamiise' in line or 'minamiise' in line.lower():
            print(f"\nMunicipalities list line: {line.strip()[:200]}")
