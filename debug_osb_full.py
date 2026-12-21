"""Find members table in current O-Soul Brothers wikitext."""
import requests, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

api_url = 'https://talod.miraheze.org/w/api.php'
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0'})

r = session.get(api_url, params={
    'action': 'parse', 'page': 'O-Soul Brothers', 'prop': 'wikitext', 'format': 'json'
})
w = r.json()['parse']['wikitext']['*']

# Find all occurrences of "Akita Prefecture" (NAOTO's birthplace)
idx = w.find('Akita Prefecture')
print(f"Length: {len(w)} chars")
print(f"Akita Prefecture found at: {idx}")

if idx >= 0:
    start = max(0, idx - 800)
    end = min(len(w), idx + 800)
    print("\n=== Context around members table ===")
    print(w[start:end])
    print("=== END ===")

# Also search for "ELLY | Performer"
idx2 = w.find('ELLY | Performer')
print(f"\nELLY | Performer found at: {idx2}")
