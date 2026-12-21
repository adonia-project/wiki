"""Debug: fetch entry 63 area from Taisen drama to see exact format."""
import requests, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

api_url = 'https://talod.miraheze.org/w/api.php'
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0'})

r = session.get(api_url, params={
    'action': 'parse', 'page': 'Taisen drama', 'prop': 'wikitext', 'format': 'json'
})
w = r.json()['parse']['wikitext']['*']

# Find "Power to Live" in the text
idx = w.find('Power to Live')
if idx >= 0:
    start = max(0, idx - 800)
    end = min(len(w), idx + 800)
    print(f"=== Context around 'Power to Live' (chars {start}-{end}) ===")
    print(w[start:end])
    print("=== END ===")
else:
    print("Could not find 'Power to Live' in the article!")
