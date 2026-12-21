"""Dump the O-Soul Brothers wikitext to file for inspection."""
import requests, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

api_url = 'https://talod.miraheze.org/w/api.php'
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0'})

r = session.get(api_url, params={
    'action': 'parse', 'page': 'O-Soul Brothers', 'prop': 'wikitext', 'format': 'json'
})
w = r.json()['parse']['wikitext']['*']

# Find Members section and print raw bytes
idx = w.find('Members')
if idx >= 0:
    end = min(len(w), idx + 1200)
    section = w[idx:end]
    print(f"=== Members section (raw repr) ===")
    print(repr(section))
    print("=== END ===")
else:
    print("Members not found")

# Write to file
out_path = "B:\\02_GIT CONNECTED\\wiki\\osb_members_section.txt"
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(w[idx:end] if idx >= 0 else "Members not found")
print(f"Wrote to {out_path}")
