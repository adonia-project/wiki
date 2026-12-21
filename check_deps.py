import requests, sys
sys.stdout.reconfigure(encoding='utf-8')
API = 'https://talod.miraheze.org/w/api.php'
s = requests.Session()
s.headers.update({'User-Agent': 'Takeru-Sync/1.0'})
titles = [
    'Template:Infobox',
    'Template:Infobox professional wrestling team',
    'Module:InfoboxImage',
    'Module:Check for unknown parameters',
    'Template:Pluralize from text',
    'Template:Short description',
    'Template:Documentation',
    'Template:Main other',
    'Module:Wikidata',
]
r = s.get(API, params={'action':'query','titles':'|'.join(titles),'format':'json'}, timeout=15)
pages = r.json()['query']['pages']
for pid, info in sorted(pages.items()):
    status = 'EXISTS' if pid != '-1' else 'MISSING'
    print(f'{info["title"]}: {status}')
