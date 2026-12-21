"""Check current ELLY wikitext via API."""
import requests, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

api_url = 'https://talod.miraheze.org/w/api.php'
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0'})

r = session.get(api_url, params={
    'action': 'parse', 'page': 'ELLY', 'prop': 'wikitext', 'format': 'json'
})
w = r.json()['parse']['wikitext']['*']

print(f"Length: {len(w)} chars")
print("=== First 2000 chars ===")
print(w[:2000])
print("=== END ===")

# Count infoboxes
infobox_count = w.count('{{Infobox')
wikitable_count = w.count('class="wikitable"')
print(f"\nInfobox templates: {infobox_count}")
print(f"Wikitable count: {wikitable_count}")
