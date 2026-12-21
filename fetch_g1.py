"""Fetch current G1 articles from TALOD so we can edit locally and push back."""
import requests, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    config = json.load(f)

api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

titles = ['G1 Climax 2026', 'G1 Climax 2026 Day 5']

r = session.get(api_url, params={'action': 'query', 'prop': 'revisions',
                                  'rvprop': 'content', 'titles': '|'.join(titles),
                                  'format': 'json'}, timeout=60)
data = r.json()
for page in data['query']['pages'].values():
    title = page['title']
    content = page['revisions'][0]['*']
    out = rf'B:\02_GIT CONNECTED\wiki\articles\{title}.mediawiki'
    with open(out, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f'{title}: {len(content)} chars -> {out}')
