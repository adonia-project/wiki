import requests, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
API = "https://talod.miraheze.org/w/api.php"
S = requests.Session(); S.headers["User-Agent"] = "Takeru-Sync/1.0"
r = S.get(API, params={"action":"query","titles":"Islands of Okaiken|List of islands of Okaiken","prop":"info","redirects":"0","format":"json","formatversion":"2"}).json()
for p in r["query"]["pages"]:
    print(p["title"], "->", "MISSING" if p.get("missing") else f"exists (pageid {p['pageid']})")
# who links to "Islands of Okaiken"?
r2 = S.get(API, params={"action":"query","list":"backlinks","bltitle":"Islands of Okaiken","bllimit":"50","format":"json"}).json()
bls = [b["title"] for b in r2["query"]["backlinks"]]
print(f"\nBacklinks to 'Islands of Okaiken' ({len(bls)}):")
for b in bls: print(" ", b)
