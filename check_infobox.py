"""Check infobox format for cities that failed pushpin map insertion."""
import requests, json, sys, re, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)
wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

for city in ['Shinagawa', 'Minatojima', 'Aizawa']:
    resp = session.get(wiki_url, params={
        'action': 'query', 'titles': city, 'prop': 'revisions',
        'rvprop': 'content', 'format': 'json'
    }, headers=headers)
    data = resp.json()
    pages = data['query']['pages']
    pid = list(pages.keys())[0]
    if 'revisions' in pages[pid]:
        content = pages[pid]['revisions'][0]['*']
        # Find any infobox-like template
        for pattern in [r'\{\{Infobox', r'\{\{infobox', r'\{\{Infobox settlement', r'\{\{Infobox City', r'\{\{City']:
            matches = list(re.finditer(pattern, content, re.IGNORECASE))
            if matches:
                for m in matches:
                    print(f'{city}: Found "{pattern}" at pos {m.start()}')
                    ctx = content[m.start():m.start()+80]
                    print(f'  Context: ...{ctx}...')
                break
        else:
            # Check first 500 chars
            print(f'{city}: No infobox found. First 300 chars:')
            print(f'  {content[:300]}')
    else:
        print(f'{city}: Page not found')
    print()
