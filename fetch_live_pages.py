import sys, json, requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
API = "https://talod.miraheze.org/w/api.php"

s = requests.Session()
s.headers.update({"User-Agent": "Takeru-Sync/1.0"})

titles = ["NOPW Wednesday Episode 8", "NOPW Wednesday Episode 9", "NOPW Wednesday Episode 11"]

for t in titles:
    # current revision metadata
    r = s.get(API, params={"action": "query", "prop": "revisions",
                           "rvprop": "ids|timestamp|user|comment|size",
                           "rvlimit": 5, "titles": t, "format": "json"}, timeout=60)
    pages = r.json()["query"]["pages"]
    for pid, page in pages.items():
        print(f"=== {t} (pageid {pid}) ===")
        for rev in page.get("revisions", []):
            print(f"  revid {rev['revid']} | {rev['timestamp']} | {rev['user']} | size {rev['size']} | {rev.get('comment','')[:80]}")
    # current wikitext
    r = s.get(API, params={"action": "query", "prop": "revisions",
                           "rvprop": "content", "rvslots": "main",
                           "titles": t, "format": "json"}, timeout=60)
    pages = r.json()["query"]["pages"]
    for pid, page in pages.items():
        content = page.get("revisions", [{}])[0].get("slots", {}).get("main", {}).get("*", "")
        out = rf"B:\02_GIT CONNECTED\wiki\_live_{t.replace(' ', '_')}.txt"
        with open(out, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  saved {len(content)} chars -> {out}")
        print(f"  first 200: {content[:200]!r}")
