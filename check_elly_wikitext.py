"""Fetch raw wikitext of ELLY article to see current state."""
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
print("=== First 1500 chars ===")
print(w[:1500])
print("=== END ===")

# Find if infobox exists
if '{{Infobox' in w:
    print("\nInfobox found")
else:
    print("\nNO infobox found!")

# Find Public image section
if 'Public image' in w:
    print("Public image section found")
else:
    print("NO Public image section found!")
