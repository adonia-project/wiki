import requests, json, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    config = json.load(f)
api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

r = session.get(api_url, params={'action': 'query', 'prop': 'revisions', 'rvprop': 'content',
                                  'titles': 'G1 Climax 2026 Day 2|G1 Climax 2026 Day 4',
                                  'format': 'json'}, timeout=60)
for page in r.json()['query']['pages'].values():
    title = page['title']
    content = page['revisions'][0]['*']
    out = rf'B:\02_GIT CONNECTED\wiki\articles\{title}.mediawiki'
    open(out, 'w', encoding='utf-8').write(content)
    # print just the results table
    i = content.find('{| class="wikitable"')
    j = content.find('|}', i)
    print('=' * 20, title, '=' * 20)
    print(content[i:j+2])
    print()
