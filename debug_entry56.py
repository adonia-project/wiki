"""Debug: fetch entries 55-57 to see which one ELLY should be added to."""
import requests, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

api_url = 'https://talod.miraheze.org/w/api.php'
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0'})

r = session.get(api_url, params={
    'action': 'parse', 'page': 'Taisen drama', 'prop': 'wikitext', 'format': 'json'
})
w = r.json()['parse']['wikitext']['*']

# Find entries 55-57
for num in ['55', '56', '57']:
    idx = w.find(f'\n|{num}\n')
    if idx < 0:
        idx = w.find(f'|{num}\n')
    if idx >= 0:
        end = min(len(w), idx + 700)
        print(f"\n=== Entry {num} ===")
        print(w[idx:end])
        print("=== END ===")
